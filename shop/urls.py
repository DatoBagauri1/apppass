from django.urls import path

from .views import trigger_email

app_name = "shop"

urlpatterns = [
    path("send-email/", trigger_email, name="trigger-email"),
]
