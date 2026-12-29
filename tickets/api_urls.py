from django.urls import path

from tickets.api_views import (
    api_analytics_summary,
    api_health,
    api_issue_token,
    api_ticket_comment,
    api_ticket_detail,
    api_ticket_escalate,
    api_tickets_collection,
)

urlpatterns = [
    path("health/", api_health, name="api_health"),
    path("auth/token/", api_issue_token, name="api_issue_token"),
    path("tickets/", api_tickets_collection, name="api_tickets_collection"),
    path("tickets/<int:id>/", api_ticket_detail, name="api_ticket_detail"),
    path("tickets/<int:id>/escalate/", api_ticket_escalate, name="api_ticket_escalate"),
    path("tickets/<int:id>/comments/", api_ticket_comment, name="api_ticket_comment"),
    path("analytics/summary/", api_analytics_summary, name="api_analytics_summary"),
]
