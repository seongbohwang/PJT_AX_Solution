from django.urls import path

from . import views


urlpatterns = [
    path("", views.chat, name="chat"),
    path("api/csrf/", views.csrf, name="chat-csrf"),
    path("api/chat/", views.chat_api, name="chat-api"),
    path("api/production/plan/", views.production_plan_api, name="production-plan-api"),
    path("api/production/chat/", views.production_chat_api, name="production-chat-api"),
]
