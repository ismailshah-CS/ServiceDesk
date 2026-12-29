import hashlib
import json

from django.contrib.auth import authenticate
from django.core.cache import cache
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from accounts.models import ApiToken, User
from organization.models import Company
from tickets.models import Notification, Ticket, TicketCategory, TicketComment
from tickets.services import (
    build_analytics_summary,
    can_access_ticket,
    notify_users,
    perform_ticket_escalation,
    scoped_tickets_for_user,
    serialize_ticket,
)

API_TOKEN_MAX_ATTEMPTS = 5
API_TOKEN_LOCKOUT_SECONDS = 300


def _resolve_api_user(request):
    """Authenticate via Authorization: Bearer <token> or active authenticated Django session."""
    auth_header = request.META.get("HTTP_AUTHORIZATION", "")
    if auth_header.startswith("Bearer "):
        raw_token = auth_header[7:].strip()
        return ApiToken.authenticate(raw_token)
    if getattr(request, "user", None) and request.user.is_authenticated:
        return request.user
    return None


def _parse_json_body(request):
    try:
        raw = request.body.decode("utf-8") if request.body else "{}"
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None


def _bearer_or_csrf_ok(request):
    """Require valid Bearer token or rely on browser session when called same-origin with token."""
    auth_header = request.META.get("HTTP_AUTHORIZATION", "")
    return auth_header.startswith("Bearer ") or (
        getattr(request, "user", None) and request.user.is_authenticated
    )


@require_GET
def api_health(request):
    return JsonResponse({"status": "ok", "api": "v1"})


@csrf_exempt
@require_POST
def api_issue_token(request):
    """Exchange email/password credentials (or active session) for a Bearer API token."""
    if request.user.is_authenticated and not request.body:
        token_obj, raw_token = ApiToken.issue_for_user(request.user, name="Workspace Token")
        return JsonResponse(
            {
                "token": raw_token,
                "prefix": token_obj.prefix,
                "user": {
                    "id": request.user.id,
                    "email": request.user.email,
                    "name": request.user.get_full_name(),
                    "role": request.user.role,
                },
            },
            status=201,
        )

    data = _parse_json_body(request)
    if data is None:
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    email = (data.get("email") or "").strip().lower()
    password = (data.get("password") or "").strip()
    label = (data.get("name") or "API Client").strip()

    if not email or not password:
        return JsonResponse({"error": "Email and password are required."}, status=400)

    ip = request.META.get("REMOTE_ADDR") or "unknown"
    key = f"api_token_fail:{hashlib.sha256(f'{ip}:{email}'.encode('utf-8')).hexdigest()[:32]}"
    if cache.get(key, 0) >= API_TOKEN_MAX_ATTEMPTS:
        return JsonResponse({"error": "Too many failed attempts. Try again later."}, status=429)

    user = authenticate(request=request, email=email, password=password)
    if user is None:
        cache.set(key, cache.get(key, 0) + 1, API_TOKEN_LOCKOUT_SECONDS)
        return JsonResponse({"error": "Invalid credentials."}, status=401)

    cache.delete(key)
    token_obj, raw_token = ApiToken.issue_for_user(user, name=label)
    return JsonResponse(
        {
            "token": raw_token,
            "prefix": token_obj.prefix,
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.get_full_name(),
                "role": user.role,
            },
        },
        status=201,
    )


@csrf_exempt
@require_http_methods(["GET", "POST"])
def api_tickets_collection(request):
    user = _resolve_api_user(request)
    if not user:
        return JsonResponse({"error": "Authentication required."}, status=401)

    if request.method == "GET":
        qs = (
            scoped_tickets_for_user(user)
            .select_related("company_id", "customer_id", "department_id", "category_id", "assigned_team_id", "assigned_agent_id")
            .order_by("-created_at")
        )
        status_filter = (request.GET.get("status") or "").strip().upper()
        priority_filter = (request.GET.get("priority") or "").strip().upper()
        escalated_filter = (request.GET.get("escalated") or "").strip().lower()
        search_q = (request.GET.get("q") or "").strip()

        if status_filter:
            qs = qs.filter(status=status_filter)
        if priority_filter:
            qs = qs.filter(priority=priority_filter)
        if escalated_filter in {"1", "true", "yes"}:
            qs = qs.filter(is_escalated=True)
        if search_q:
            qs = qs.filter(Q(ticket_number__icontains=search_q) | Q(subject__icontains=search_q))

        try:
            limit = min(max(int(request.GET.get("limit", 50)), 1), 100)
        except ValueError:
            limit = 50

        items = [serialize_ticket(t) for t in qs[:limit]]
        return JsonResponse({"count": len(items), "results": items})

    if user.role not in {"COMPANY_ADMIN", "MANAGER", "AGENT", "CUSTOMER"}:
        return JsonResponse({"error": "Permission denied."}, status=403)

    company = Company.objects.filter(id=user.company_id).first()
    if not company:
        return JsonResponse({"error": "No organization associated with account."}, status=403)

    data = _parse_json_body(request)
    if data is None:
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    subject = (data.get("subject") or "").strip()
    description = (data.get("description") or "").strip()
    priority = (data.get("priority") or Ticket.Priority.MEDIUM).strip().upper()
    category_id = data.get("category_id")

    if user.role == "CUSTOMER":
        customer_obj = user
    else:
        customer_obj = User.objects.filter(
            id=data.get("customer_id"), company=company, role="CUSTOMER", is_active=True
        ).first()

    category_obj = TicketCategory.objects.filter(id=category_id, company_id=company).first()
    if not customer_obj or not category_obj or not subject or priority not in {c[0] for c in Ticket.Priority.choices}:
        return JsonResponse(
            {"error": "Valid subject, category_id, priority, and customer_id (for staff) are required."},
            status=400,
        )

    ticket_count = Ticket.objects.filter(company_id=company).count()
    ticket_number = f"TKT-{company.name}-{ticket_count + 1}"
    ticket_obj = Ticket.objects.create(
        ticket_number=ticket_number,
        company_id=company,
        customer_id=customer_obj,
        category_id=category_obj,
        subject=subject[:100],
        description=description,
        priority=priority,
    )

    company_staff = list(
        User.objects.filter(company=company, role__in=["COMPANY_ADMIN", "MANAGER"], is_active=True)
    )
    notify_users(
        [*company_staff, customer_obj],
        ticket=ticket_obj,
        title=f"New Ticket {ticket_number}",
        message=f"{subject[:90]} ({ticket_obj.get_priority_display()})",
        kind=Notification.Kind.CREATED,
        exclude_user=user,
    )
    return JsonResponse(serialize_ticket(ticket_obj, include_details=True), status=201)


@require_GET
def api_ticket_detail(request, id):
    user = _resolve_api_user(request)
    if not user:
        return JsonResponse({"error": "Authentication required."}, status=401)

    ticket = get_object_or_404(
        Ticket.objects.select_related(
            "company_id", "customer_id", "department_id", "category_id", "assigned_team_id", "assigned_agent_id"
        ),
        id=id,
    )
    if not can_access_ticket(user, ticket):
        return JsonResponse({"error": "Permission denied."}, status=403)

    return JsonResponse(serialize_ticket(ticket, include_details=True))


@csrf_exempt
@require_POST
def api_ticket_escalate(request, id):
    user = _resolve_api_user(request)
    if not user:
        return JsonResponse({"error": "Authentication required."}, status=401)

    ticket = get_object_or_404(Ticket, id=id)
    if not can_access_ticket(user, ticket):
        return JsonResponse({"error": "Permission denied."}, status=403)

    data = _parse_json_body(request)
    if data is None:
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    reason = (data.get("reason") or "").strip()
    try:
        level = int(data.get("level", 1))
    except (TypeError, ValueError):
        level = 1

    try:
        perform_ticket_escalation(ticket, user, reason=reason, level=level)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    return JsonResponse(serialize_ticket(ticket, include_details=True))


@csrf_exempt
@require_POST
def api_ticket_comment(request, id):
    user = _resolve_api_user(request)
    if not user:
        return JsonResponse({"error": "Authentication required."}, status=401)

    ticket = get_object_or_404(Ticket, id=id)
    if user.role != "AGENT" or not can_access_ticket(user, ticket):
        return JsonResponse({"error": "Only the assigned agent can post status updates."}, status=403)

    data = _parse_json_body(request)
    if data is None:
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    comment = (data.get("comment") or "").strip()
    status_val = (data.get("status") or ticket.status).strip().upper()
    if not comment or status_val not in {c[0] for c in Ticket.Status.choices}:
        return JsonResponse({"error": "Valid status and non-empty comment are required."}, status=400)

    TicketComment.objects.create(ticket=ticket, user=user, comment=comment)
    ticket.status = status_val
    ticket.save()

    company_staff = list(
        User.objects.filter(company=ticket.company_id, role__in=["COMPANY_ADMIN", "MANAGER"], is_active=True)
    )
    notify_users(
        [ticket.customer_id, *company_staff],
        ticket=ticket,
        title=f"{ticket.ticket_number} Updated ({ticket.get_status_display()})",
        message=comment[:160],
        kind=Notification.Kind.STATUS_CHANGED,
        exclude_user=user,
    )
    return JsonResponse(serialize_ticket(ticket, include_details=True))


@require_GET
def api_analytics_summary(request):
    user = _resolve_api_user(request)
    if not user:
        return JsonResponse({"error": "Authentication required."}, status=401)

    days = request.GET.get("days")
    summary = build_analytics_summary(scoped_tickets_for_user(user), days=days)
    return JsonResponse({"scope_role": user.role, **summary})
