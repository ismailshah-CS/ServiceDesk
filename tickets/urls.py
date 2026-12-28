from django.urls import path

from tickets.views import *

urlpatterns = [
    path("view_ticket_categories/<int:id>",view_ticket_categories,name="view_ticket_categories"),
    path("add_ticket_category/<int:id>",add_ticket_category,name="add_ticket_category"),

    path("create_tickets",create_tickets,name="create_tickets"),
    path("assign_to_agents/<int:id>",assign_to_agents,name="assign_to_agents"),
    path("get_department_teams",get_department_teams,name="get_department_teams"),
    path("get_team_agents",get_team_agents,name="get_team_agents"),

    path("view_assigned_tickets",view_assigned_tickets,name="view_assigned_tickets"),

    path("view_ticket/<int:id>",view_ticket,name="view_ticket"),

    path("download_attachment/<int:id>",download_attachment,name="download_attachment"),

    path("ticket_comment/<int:id>",ticket_comment,name="ticket_comment"),
]
