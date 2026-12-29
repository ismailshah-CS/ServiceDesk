from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render

from accounts.models import User
from organization.models import Company, Department


def _strip(value):
    return value.strip() if isinstance(value, str) else ""


def login(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        email = _strip(request.POST.get("email")).lower()
        password = _strip(request.POST.get("password"))
        user = authenticate(email=email, password=password)

        if user is None:
            return render(request, "accounts/login.html", {"error": "Invalid Email or Password."})
        auth_login(request, user)
        return redirect("dashboard")

    return render(request, "accounts/login.html")


@login_required
def logout(request):
    auth_logout(request)
    messages.info(request, "You have been signed out.")
    return redirect("login")


@login_required
def sign_up(request):
    if request.user.role not in {"SUPER_ADMIN", "COMPANY_ADMIN", "MANAGER"}:
        return HttpResponseForbidden("You do not have permission to create users.")

    if request.user.role == "SUPER_ADMIN":
        roles = User.Role.choices[1]
        companies = Company.objects.all()
        context = {
            "roles": roles,
            "companies": companies,
        }
        allowed_roles = {User.Role.COMPANY_ADMIN}
    else:
        if request.user.role == "COMPANY_ADMIN":
            roles = User.Role.choices[2:]
        else:
            roles = User.Role.choices[3:]
        allowed_roles = {choice[0] for choice in roles}
        context = {
            "roles": roles,
            "departments": Department.objects.filter(is_active=True, company=request.user.company).all(),
        }

    if request.method == "POST":
        f_name = _strip(request.POST.get("f_name"))
        l_name = _strip(request.POST.get("l_name"))
        phone = _strip(request.POST.get("phone"))
        email = _strip(request.POST.get("email")).lower()
        password = _strip(request.POST.get("password"))
        role = request.POST.get("role")

        if request.user.role == "SUPER_ADMIN":
            company = Company.objects.filter(id=request.POST.get("company")).first()
        else:
            company = request.user.company

        if company is None:
            return render(request, "accounts/signup.html", {"context": context, "error": "Please Select Valid Company!"})

        if role not in allowed_roles:
            return render(request, "accounts/signup.html", {"context": context, "error": "Invalid Role Selected!"})

        if request.user.role == "SUPER_ADMIN":
            existing_admin = User.objects.filter(role="COMPANY_ADMIN", company=company).first()
            if existing_admin:
                return render(
                    request,
                    "accounts/signup.html",
                    {
                        "context": context,
                        "error": f"{existing_admin.first_name} {existing_admin.last_name} Company Admin Already Exists In {company.name}!",
                    },
                )
            department = None
        else:
            department_id = request.POST.get("department")
            department = Department.objects.filter(id=department_id, company=company, is_active=True).first()

        if User.objects.filter(email=email).exists():
            return render(request, "accounts/signup.html", {"context": context, "error": "Email Is Already Exists!"})

        if not email.endswith("@gmail.com") or email.count("gmail.com") != 1:
            return render(request, "accounts/signup.html", {"context": context, "error": "Please Enter Valid Email!"})

        if User.objects.filter(phone=phone).exists():
            return render(request, "accounts/signup.html", {"context": context, "error": "Phone Number Is Already Exists!"})

        if len(phone) != 10 or not phone.isdigit() or phone[0] not in "6789":
            if len(phone) != 10 or not phone.isdigit():
                return render(
                    request,
                    "accounts/signup.html",
                    {"context": context, "error": "Phone Number Must Be Contain 10 Digits!"},
                )
            return render(request, "accounts/signup.html", {"context": context, "error": "Please Enter Valid Phone Number!"})

        if len(password) < 8:
            return render(
                request,
                "accounts/signup.html",
                {"context": context, "error": "Password Must Be Contain 8 Digits!"},
            )

        if password == "12345678":
            return render(request, "accounts/signup.html", {"context": context, "error": "Password Must Not Be Simple!"})

        if request.user.role == "SUPER_ADMIN":
            User.objects.create_user(
                first_name=f_name.capitalize(),
                last_name=l_name.capitalize(),
                phone=phone,
                email=email,
                password=password,
                company=company,
                role=role,
            )
            messages.success(
                request,
                f"{f_name.capitalize()} {l_name.capitalize()} Is Now Company Admin Of {company.name}!",
            )
        else:
            User.objects.create_user(
                first_name=f_name.capitalize(),
                last_name=l_name.capitalize(),
                phone=phone,
                email=email,
                password=password,
                company=company,
                department=department,
                role=role,
            )
            messages.success(
                request,
                f"{f_name.capitalize()} {l_name.capitalize()} Is Now {role.capitalize()} Of {company.name}!",
            )

        return redirect("dashboard")

    return render(request, "accounts/signup.html", {"context": context})
