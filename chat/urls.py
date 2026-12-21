from django.urls import path

from . import views


urlpatterns = [
    path("", views.chat, name="chat"),
    path("api/csrf/", views.csrf, name="chat-csrf"),
    path("api/chat/", views.chat_api, name="chat-api"),
]
