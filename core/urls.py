from django.urls import path

from core.views import (
    analytics_report,
    api_tokens_page,
    dashboard,
    export_analytics_csv,
    health_check,
    landing_page,
    service_worker,
    web_manifest,
)

urlpatterns = [
    path("", landing_page, name="landing_page"),
    path("dashboard", dashboard, name="dashboard"),
    path("analytics/", analytics_report, name="analytics_report"),
    path("analytics/export/", export_analytics_csv, name="export_analytics_csv"),
    path("api-tokens/", api_tokens_page, name="api_tokens"),
    path("health/", health_check, name="health_check"),
    path("sw.js", service_worker, name="service_worker"),
    path("manifest.webmanifest", web_manifest, name="web_manifest"),
]
