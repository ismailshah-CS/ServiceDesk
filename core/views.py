import json

from pathlib import Path
from django.conf import settings
from django.db import connection
from django.http import FileResponse, Http404, HttpResponseForbidden, JsonResponse
from django.shortcuts import render
from accounts.models import User
from core.models import SystemMaster
from organization.models import Company, Department, Team
from tickets.models import Ticket
from django.contrib.auth.decorators import login_required


def landing_page(request):
    return render(request,"core/landing_page.html")


def health_check(request):
    connection.ensure_connection()
    return JsonResponse({"status": "ok"})


def _serve_static_root_asset(filename, content_type):
    asset_path = Path(settings.BASE_DIR) / "static" / filename
    if not asset_path.is_file():
        raise Http404()
    return FileResponse(asset_path.open("rb"), content_type=content_type)


def service_worker(request):
    response = _serve_static_root_asset("sw.js", "application/javascript")
    response["Service-Worker-Allowed"] = "/"
    response["Cache-Control"] = "no-cache"
    return response


def web_manifest(request):
    return _serve_static_root_asset("manifest.webmanifest", "application/manifest+json")


@login_required
def dashboard(request):
    user = request.user

    if user.role == "CUSTOMER":
        context = {
            "open_tickets": Ticket.objects.filter(status="OPEN",customer_id = user.id,company_id = user.company).count(),
            "assigned_tickets": Ticket.objects.filter(status="ASSIGNED",customer_id = user.id,company_id = user.company).count(),
            "in_progress_tickets": Ticket.objects.filter(status="IN_PROGRESS",customer_id = user.id,company_id = user.company).count(),
            "pending_tickets": Ticket.objects.filter(status="PENDING",customer_id = user.id,company_id = user.company).count(),
            "resolved_tickets": Ticket.objects.filter(status="RESOLVED",customer_id = user.id,company_id = user.company).count(),
            "closed_tickets": Ticket.objects.filter(status="CLOSED",customer_id = user.id,company_id = user.company).count(),
        }

    elif user.role == "COMPANY_ADMIN" or user.role=="MANAGER":
        context = {
            "open_tickets": Ticket.objects.filter(status="OPEN",company_id = user.company).count(),
            "assigned_tickets": Ticket.objects.filter(status="ASSIGNED",company_id = user.company).count(),
            "in_progress_tickets": Ticket.objects.filter(status="IN_PROGRESS",company_id = user.company).count(),
            "pending_tickets": Ticket.objects.filter(status="PENDING",company_id = user.company).count(),
            "resolved_tickets": Ticket.objects.filter(status="RESOLVED",company_id = user.company).count(),
            "closed_tickets": Ticket.objects.filter(status="CLOSED",company_id = user.company).count(),
        }

    elif user.role == "AGENT":
        context = {
            "open_tickets": Ticket.objects.filter(status="OPEN",assigned_agent_id = user).count(),
            "assigned_tickets": Ticket.objects.filter(status="ASSIGNED",assigned_agent_id = user).count(),
            "in_progress_tickets": Ticket.objects.filter(status="IN_PROGRESS",assigned_agent_id = user).count(),
            "pending_tickets": Ticket.objects.filter(status="PENDING",assigned_agent_id = user).count(),
            "resolved_tickets": Ticket.objects.filter(status="RESOLVED",assigned_agent_id = user).count(),
            "closed_tickets": Ticket.objects.filter(status="CLOSED",assigned_agent_id = user).count(),
        }

    elif user.role == "SUPER_ADMIN":
        context = {
            "organizations": Company.objects.count(),
            "departmnets": Department.objects.count(),
            "teams": Team.objects.count(),
            "users": User.objects.exclude(role="SUPER_ADMIN").count(),
            "created_tickets": Ticket.objects.count(),
            "closed_tickets": Ticket.objects.filter(status="CLOSED").count(),
        }
    else:
        return HttpResponseForbidden("You do not have permission to access the dashboard.")

    return render(request, "core/dashboard.html", context)
