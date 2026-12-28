from django.contrib import messages
from django.shortcuts import redirect, render
from django.contrib.auth import authenticate,login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required

from accounts.models import *
from organization.models import *

def login(request):
    if request.method=="POST":
        email = request.POST.get("email").strip()
        password = request.POST.get("password").strip()
        user = authenticate(email=email,password=password)

        if user is None:
            return render(request,"accounts/login.html",{"error":"Invalid Email or Password."})
        else:
            auth_login(request,user)
            return redirect("dashboard")

    return render(request,"accounts/login.html")




@login_required
def logout(request):
    auth_logout(request)
    return redirect("login")




@login_required
def sign_up(request):
        if request.user.role in ["SUPER_ADMIN","COMPANY_ADMIN","MANAGER"]:

            if request.user.role=="SUPER_ADMIN":
                roles = User.Role.choices[1]
                companies = Company.objects.all()
                context = {
                    "roles":roles,
                    "companies":companies
                }

            else: 
                if request.user.role=="COMPANY_ADMIN":
                    roles = User.Role.choices[2:]
                elif request.user.role=="MANAGER":
                    roles = User.Role.choices[3:]

                context = {
                    "roles":roles,
                    "departments": Department.objects.filter(is_active=True,company=request.user.company).all()
                }

            
            if request.method == "POST":
                f_name = request.POST.get("f_name")
                l_name = request.POST.get("l_name")
                phone = request.POST.get("phone")
                email = request.POST.get("email")
                password = request.POST.get("password")

                company_id = request.POST.get("company")
                company = Company.objects.filter(id=company_id).first()

                if request.user.role == "SUPER_ADMIN":
                    existing_admin = User.objects.filter(role = "COMPANY_ADMIN",company=company).first()
                    if existing_admin:
                        return render(request,"accounts/signup.html",{"context":context,"error":f"{existing_admin.first_name} {existing_admin.last_name} Company Admin Already Exists In {company.name}!"})

                if request.user.role != "SUPER_ADMIN":
                    department_id = request.POST.get("department")
                    department = Department.objects.filter(id=department_id).first()

                role = request.POST.get("role")

                existing_user = User.objects.filter(email=email.strip()).first()
                if existing_user:
                    return render(request,"accounts/signup.html",{"context":context,"error":"Email Is Already Exists!"})

                if not email.endswith("@gmail.com") or email.count("gmail.com")!=1:
                    return render(request,"accounts/signup.html",{"context":context,"error":"Please Enter Valid Email!"})

                existing_phone = User.objects.filter(phone=phone.strip()).first()
                if existing_phone:
                    return render(request,"accounts/signup.html",{"context":context,"error":"Phone Number Is Already Exists!"})


                if len(phone)!=10:
                    return render(request,"accounts/signup.html",{"context":context,"error":"Phone Number Must Be Contain 10 Digits!"})
                
                if phone[0] not in "6789":
                    return render(request,"accounts/signup.html",{"context":context,"error":"Please Enter Valid Phone Number!"})

                if len(password)<8:
                    return render(request,"accounts/signup.html",{"context":context,"error":"Password Must Be Contain 8 Digits!"})

                if password=="12345678":
                    return render(request,"accounts/signup.html",{"context":context,"error":"Password Must Not Be Simple!"})


                if request.user.role=="SUPER_ADMIN":
                    User.objects.create_user(
                        first_name = f_name.strip().capitalize(),
                        last_name = l_name.strip().capitalize(),
                        phone=phone.strip(),
                        email=email.strip().lower(),
                        password=password.strip(),
                        company=company,
                        role=role
                    )
                    messages.success(request,f"{f_name.strip().capitalize()} {l_name.strip().capitalize()} Is Now Company Admin Of {company.name}!")

                else:
                    User.objects.create_user(
                        first_name = f_name.strip().capitalize(),
                        last_name = l_name.strip().capitalize(),
                        phone=phone.strip(),
                        email=email.strip().lower(),
                        password=password.strip(),
                        company=company,
                        department=department,
                        role=role,
                    )
                    messages.success(request,f"{f_name.strip().capitalize()} {l_name.strip().capitalize()} Is Now {role.capitalize()} Of {company.name}!")

                return redirect("dashboard")
        
        return render(request,"accounts/signup.html",{"context":context})