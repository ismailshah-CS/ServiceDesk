from django.urls import path

from core.views import *

urlpatterns = [
    path("",landing_page, name="landing_page"),
    path("dashboard",dashboard,name="dashboard"),
    path("health/",health_check,name="health_check"),
    path("sw.js",service_worker,name="service_worker"),
    path("manifest.webmanifest",web_manifest,name="web_manifest"),
]
