from django.urls import path

from organization.views import *


urlpatterns = [
    path("home",home,name="home"),

    path("add_company",add_company,name="add_company"),
    path("update_company/<int:id>",update_company,name="update_company"),
    path("delete_company/<int:id>",delete_company,name="delete_company"),

    path("add_department",add_department,name="add_department"),
    path("update_department/<int:id>",update_department,name="update_department"),
    path("delete_department/<int:id>",delete_department,name="delete_department"),

    path("add_view_teams/<int:id>",add_view_teams,name="add_view_teams"),

    path("add_team_member/<int:id>",add_team_member,name="add_team_member"),
]
