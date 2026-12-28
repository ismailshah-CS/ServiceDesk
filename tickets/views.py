import os
from django.contrib import messages
from django.db.models import Q
from django.http import FileResponse, JsonResponse
from django.shortcuts import redirect, render
from accounts.models import User
from organization.models import Company, Department
from tickets.models import *
from django.contrib.auth.decorators import login_required


@login_required
def view_ticket_categories(request,id):
    user = request.user
    if user.role in ["SUPER_ADMIN","COMPANY_ADMIN","MANAGER","AGENT"]:
        context = {
            "company" : Company.objects.filter(id=id).first(),
            "categories" : TicketCategory.objects.filter(company_id=id).order_by("id").all()
        }
    return render(request,"tickets/view_tickets_category.html",{"context":context})




@login_required
def add_ticket_category(request,id):
    user = request.user
    if user.role in ["COMPANY_ADMIN","MANAGER"]:
        company = Company.objects.filter(id=id).first()
        if request.method=="POST":
            name=request.POST.get("name").strip().title()
            description = request.POST.get("description").strip()
            company_id = company

            existing_category = TicketCategory.objects.filter(Q(name__iexact=name) & Q(company_id=company_id)).exists()
            if existing_category:
                return render(request,"tickets/add_ticket_category.html",{"error":f"{name} Category Is Already Exists In {company.name}","id":id})

            TicketCategory.objects.create(
                name=name,
                description=description,
                company_id=company_id
            )

            messages.success(request,f"{name} Category Added In {company.name} Successfully!")
            return redirect("view_ticket_categories",id)
        return render(request,"tickets/add_ticket_category.html",{"id":id})




@login_required
def create_tickets(request):
    user = request.user
    if user.role in ["COMPANY_ADMIN","MANAGER","AGENT","CUSTOMER"]:
        company = Company.objects.filter(id=user.company.id).first()
        customers = User.objects.filter(role="CUSTOMER",company=company,is_active=True)
        categories = TicketCategory.objects.filter(company_id=company).order_by("id")
        context = {
            "company": company,
            "customers": customers,
            "categories": categories,
            "priorities": Ticket.Priority.choices
        }

        if request.method=="POST":

            customer=request.POST.get("customer")
            customer_id = User.objects.filter(id=customer).first()

            category=request.POST.get("category")
            category_id = TicketCategory.objects.filter(id=category).first()

            subject=request.POST.get("subject").strip()
            description=request.POST.get("description").strip()
            priority=request.POST.get("priority")

            ticket = Ticket.objects.filter(company_id=company).count()
            if ticket:
                ticket_number = f"TKT-{company.name}-{ticket+1}"
            else:
                ticket_number = f"TKT-{company.name}-1"

            filename = request.POST.get("filename").strip()
            file = request.FILES.getlist("file")
          

            allowed_ext = [".png",".jpeg",".jpg",".pdf"]

            if filename and file :
                for i in file:
                    uploaded_file=i.name
                    ext = os.path.splitext(uploaded_file)[1]
                    if ext not in allowed_ext:
                        context["customer_id"]=customer_id
                        context["category_id"]=category_id
                        context["subject"]=subject
                        context["description"]=description
                        context["priority"]=priority
                        context["filename"]=filename
                        return render(request,"tickets/create_tickets.html",{"context":context,"error":"Please Select Valid File/Files!"})


            ticket_obj=Ticket.objects.create(
                ticket_number=ticket_number,
                company_id=company,
                customer_id=customer_id,
                category_id=category_id,
                subject=subject,
                description=description,
                priority=priority
            )

            file = request.FILES.getlist("file")
            if filename or file:        
                for i in file:
                    print(i)
                    TicketAttachment.objects.create(
                        ticket=ticket_obj,
                        uploaded_by = request.user,
                        file=i,
                        filename=filename,
                        file_size=i.size
                    )

            messages.success(request,f"{ticket_number} Raised of {customer_id.first_name} {customer_id.last_name} Successfully!")
            return redirect("dashboard")

        return render(request,"tickets/create_tickets.html",{"context":context})


@login_required
def view_assigned_tickets(request):
    user = request.user
    if user.role=="CUSTOMER":
        tickets = Ticket.objects.filter(customer_id = user.id,company_id=user.company).order_by("id").all()

    elif user.role=="COMPANY_ADMIN" or request.user.role=="MANAGER"  :
        tickets = Ticket.objects.filter(company_id= user.company).order_by("id").all()

    elif user.role=="AGENT":
        tickets = Ticket.objects.filter(assigned_agent_id=user.id).order_by("id").all()

    elif user.role=="SUPER_ADMIN":
        tickets = Ticket.objects.all().order_by("id","company_id")
  
    return render(request,"tickets/view_assigned_tickets.html",{"tickets":tickets})



@login_required
def view_ticket(request,id):
    ticket = Ticket.objects.filter(id=id).prefetch_related("tkt_attachment")
    return render(request,"tickets/view_ticket.html",{"ticket":ticket})



@login_required
def download_attachment(request,id):
    attachment = TicketAttachment.objects.filter(id=id).first()
    original_name = attachment.file.name
    extension = os.path.splitext(original_name)[1]

    custom_name = f"{attachment.filename}-{attachment.ticket.customer_id.first_name}-{attachment.ticket.customer_id.id}{extension}"
    
    return FileResponse(attachment.file.open("rb"),as_attachment=True,filename=custom_name)




@login_required
def assign_to_agents(request, id):
    if request.user.role in ["COMPANY_ADMIN","MANAGER"]:
        ticket = Ticket.objects.get(id=id)
        company = request.user.company
        departments = Department.objects.filter(company=company.id,is_active=True)
        priorities = Ticket.Priority.choices

        context = {
                "ticket": ticket,
                "departments": departments,
                "priorities": priorities
        }

        if request.method == "POST":
            department_id = request.POST.get("department")
            team_id = request.POST.get("team")
            agent_id = request.POST.get("agent")
            priority = request.POST.get("priority")
    
            department = Department.objects.filter(id=department_id).first()
            team = Team.objects.filter(id=team_id, department_id=department.id).first()
            user = User.objects.filter(id=agent_id).first()
            

            ticket.department_id = department
            ticket.assigned_team_id = team
            ticket.assigned_agent_id = user
            ticket.priority = priority
            ticket.status = "ASSIGNED"
            ticket.save()


            messages.success(request,f"{ticket.ticket_number} Ticket Assigned Successfully To {user.first_name}")
            return redirect("view_assigned_tickets")


        return render(request, "tickets/assign_to_agents.html", context)


@login_required
def get_department_teams(request):
    department_id = request.GET.get("department_id")
    department = Department.objects.filter(id=department_id,is_active=True)
    teams = Team.objects.filter(department_id=department.id,is_active=True).values("id", "name")
    return JsonResponse({"teams": list(teams)})


@login_required
def get_team_agents(request):
    department_id = request.GET.get("department_id")
    team_id = request.GET.get("team_id")
    team = Team.objects.filter(id=team_id,department_id=department_id,)
    agents = TeamMembership.objects.filter(team_id=team.id,user_id__role="AGENT",is_active=True).values("user_id__id","user_id__first_name","user_id__last_name")
    return JsonResponse({"agents": list(agents)})


@login_required
def ticket_comment(request,id):
    ticket = Ticket.objects.filter(id=id).first()
    context = {
        "ticket" : ticket,
        "status" : Ticket.Status.choices
    }

    if request.method=="POST":
        user = request.user
        if user.role == "AGENT":
            status = request.POST.get("status")
            comment = request.POST.get("comment")
            user=User.objects.filter(id=user.id).first()
        
    
            TicketComment.objects.create(
                ticket=ticket,
                user=request.user,
                comment=comment
            )

            ticket.status=status
            ticket.save()
    
            messages.success(request,f"Comment Raised Successfully For {ticket.ticket_number}")
            return redirect("view_assigned_tickets")
    return render(request,"tickets/ticket_comment.html",{"context":context})