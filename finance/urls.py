from django.urls import path

from . import views


urlpatterns = [
    path("api/finance/search/", views.search, name="finance-search"),
    path("api/finance/report/", views.report, name="finance-report"),
    path("api/finance/insight/", views.insight, name="finance-insight"),
]
