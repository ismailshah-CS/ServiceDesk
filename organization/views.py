from django.contrib import messages
from django.db.models import Q, Prefetch
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required


from organization.models import *

@login_required
def home(request):
    if request.user.role == "SUPER_ADMIN":
        company = Company.objects.prefetch_related("departments").all()
    elif request.user.role == "COMPANY_ADMIN" or request.user.role == "MANAGER":
        company = Company.objects.filter(id=request.user.company.id).prefetch_related("departments").all()

    return render(request,"organization/home.html",{"company":company})



@login_required
def add_company(request):
    if request.user.role=="SUPER_ADMIN":
        if request.method=="POST":
            name = request.POST.get("name").strip().title()
            email = request.POST.get("email").strip().lower()
            phone = request.POST.get("phone").strip()
            address = request.POST.get("address").strip()

            existing_email = Company.objects.filter(email=email).first()
            existing_phone = Company.objects.filter(phone=phone).first()

            if existing_email and existing_phone:
                return render(request,"organization/add_company.html",{"error":"Email and Phone Number Is Already Exists."})
            elif existing_email:
                return render(request,"organization/add_company.html",{"error":"Email Is Already Exists."})
            elif existing_phone:
                return render(request,"organization/add_company.html",{"error":"Phone Number Is Already Exists."})

            if not email.endswith("@gmail.com") or email.count("gmail.com")!=1:
                return render(request,"organization/add_company.html",{"error":"Please Enter Valid Email!"})

            if len(phone)!=10:
                return render(request,"organization/add_company.html",{"error":"Phone Number Must Be Contain 10 Digits!"})
            
            if phone[0] not in "6789":
                return render(request,"organization/add_company.html",{"error":"Please Enter Valid Phone Number!"})


            Company.objects.create(
                name=name,
                email=email,
                phone=phone,
                address=address
            )

            messages.success(request,f"{name.upper()} Organization Created Successfully!")
            return redirect("home")
    return render(request,"organization/add_company.html")




@login_required
def update_company(request,id):
    company = Company.objects.filter(id = id).first()
    if request.user.role=="SUPER_ADMIN":
        if request.method=="POST":
            name = request.POST.get("name").strip().title()
            email = request.POST.get("email").strip().lower()
            phone = request.POST.get("phone").strip()
            address = request.POST.get("address").strip()

            existing_email = Company.objects.filter(email=email).exclude(id=id).first()
            existing_phone = Company.objects.filter(phone=phone).exclude(id=id).first()

            if existing_email and existing_phone:
                return render(request,"organization/update_company.html",{"company":company,"error":"Email and Phone Number Is Already Exists."})
            elif existing_email:
                return render(request,"organization/update_company.html",{"company":company,"error":"Email Is Already Exists."})
            elif existing_phone:
                return render(request,"organization/update_company.html",{"company":company,"error":"Phone Number Is Already Exists."})

            if not email.endswith("@gmail.com") or email.count("gmail.com")!=1:
                return render(request,"organization/update_company.html",{"error":"Please Enter Valid Email!"})

            if len(phone)!=10:
                return render(request,"organization/update_company.html",{"error":"Phone Number Must Be Contain 10 Digits!"})
            
            if phone[0] not in "6789":
                return render(request,"organization/update_company.html",{"error":"Please Enter Valid Phone Number!"})

            company.name = name
            company.email=email
            company.phone=phone
            company.address=address
            company.save()
            
            
            messages.success(request, f"{name.upper()} Organization Updated Successfully!")
            return redirect("home")
    return render(request,"organization/update_company.html",{"company":company})






@login_required
def delete_company(request,id):
    if request.user.role == "SUPER_ADMIN":
        company = Company.objects.filter(id=id).first()
        if company.is_active:
            company.is_active = False
            company.save()
            messages.success(request,f"{company.name.upper()} Organization Deactivated Successfully!")
            return redirect("home")
        else:
            company.is_active = True
            company.save()
            messages.success(request,f"{company.name.upper()} Organization Activated Successfully!")
            return redirect("home")





@login_required
def add_department(request):
    user = request.user
    company = Company.objects.filter(id=user.company.id).first()
    if user.role == "COMPANY_ADMIN":
        if request.method=="POST":
            name = request.POST.get("department").strip().title()
            description = request.POST.get("description").strip()

            existing_department = Department.objects.filter(Q(name__iexact = name) & Q(company=company)).exists()
            if existing_department:
                return render(request,"organization/add_department.html",{"company":company,"error":f"{name} Is Already Exists in {company.name}"})

            Department.objects.create(
                company=company,
                name=name,
                description=description
            )
            messages.success(request,f"{name} Department Added In {company} Successfully!")
            return redirect("home")
    return render(request,"organization/add_department.html",{"company":company})





@login_required
def update_department(request,id):
    user = request.user
    department = Department.objects.filter(id=id).first()
    company = Company.objects.filter(id=user.company.id).first()
    if user.role == "COMPANY_ADMIN":
        if request.method=="POST":
            name = request.POST.get("department").strip().title()
            description = request.POST.get("description").strip()

            existing_department = Department.objects.filter(Q(name__iexact = name) & Q(company=company)).exclude(id=id).exists()
            if existing_department:
                return render(request,"organization/update_department.html",{"company":company,"error":f"{name} Is Already Exists in {company.name}"})

            department.company=company
            department.name=name
            department.description=description
            department.save()

            messages.success(request,f"{name} Department of {company} Updated Successfully!")
            return redirect("home")
        
    return render(request,"organization/update_department.html",{"department":department,"company":company})


@login_required
def delete_department(request,id):
    if request.user.role == "COMPANY_ADMIN":
        department = Department.objects.filter(id=id).first()
        department.is_active=False
        department.save()
        messages.success(request,f"{department.name} Department of {department.company} Deleted Successfully!")
        return redirect("home")





@login_required
def add_view_teams(request,id):
    user = request.user
    departments = Prefetch("departments",queryset=Department.objects.filter(is_active=True))
    company = Company.objects.filter(id=id).prefetch_related(departments).first()
    if user.role in ["COMPANY_ADMIN","MANAGER"]:
        if request.method=="POST":
            department = request.POST["department"]
            department_id = Department.objects.filter(id=department).first()

            name = request.POST["name"].strip().title()
            description = request.POST["description"].strip()

            existing_team = Team.objects.filter(Q(name__iexact=name) & Q(department_id=department_id))
            if existing_team:
                messages.error(request,f"{name} Already Exists In {department_id.name}")
                return redirect("add_view_teams",id)

            Team.objects.create(
                department_id = department_id,
                name=name,
                description=description
            )

            messages.success(request,f"{name} Added In {department_id.name} Successfully!")
            return redirect("add_view_teams",id)
    return render(request,"organization/teams.html",{"company":company})




@login_required
def add_team_member(request,id):
    user = request.user
    team = Team.objects.filter(id=id).first()
    company = team.department_id.company
    department = team.department_id 
    users = User.objects.filter(role="AGENT",department=department,is_active=True)

    context = {
        "team":team,
        "users":users,
        "department":department
    }

    if user.role in ["COMPANY_ADMIN","MANAGER"]:
        if request.method=="POST":
            user_id = request.POST.get("name")
            user = User.objects.filter(id=user_id).first()
            designation = request.POST.get("designation").strip()

            existing_user = TeamMembership.objects.filter(user=user).first()
            if existing_user:
                return render(request,"organization/team_members.html",{"context":context,"error":f"{user.first_name} {user.last_name} Is Already Member Of {existing_user.team.name}"}) 

            TeamMembership.objects.create(
                team=team,
                user=user,
                designation=designation
            )
        
            messages.success(request,f"{user.first_name} {user.last_name} Is Now Member Of {team.name}")
            return redirect("add_view_teams",company.id)
    
    return render(request,"organization/team_members.html",{"context":context})