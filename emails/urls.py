from django.urls import path

from .views import SendEmailAPIView

app_name = "emails"

urlpatterns = [
    path("send-email/", SendEmailAPIView.as_view(), name="send-email"),
]
