import json
import logging

from django.conf import settings
from django.core.mail import EmailMessage
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .serializers import SendEmailSerializer

logger = logging.getLogger(__name__)


class SendEmailAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "send_email"

    def post(self, request, *args, **kwargs):
        serializer = SendEmailSerializer(data=self._build_serializer_data(request))

        if not serializer.is_valid():
            return Response(
                {
                    "error": "Invalid data",
                    "details": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
            logger.error("Email configuration is incomplete.")
            return Response(
                {"error": "Email sending failed"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        validated_data = serializer.validated_data
        # EmailMessage is used because this API supports multiple attachments,
        # and send_mail is not a clean fit for attachment-heavy requests.
        email = EmailMessage(
            subject=validated_data["subject"],
            body=self._build_email_body(validated_data),
            from_email=settings.EMAIL_HOST_USER,
            to=[settings.EMAIL_API_RECIPIENT],
        )

        for attachment in validated_data.get("attachments", []):
            if hasattr(attachment, "seek"):
                attachment.seek(0)
            email.attach(
                attachment.name,
                attachment.read(),
                getattr(attachment, "content_type", None)
                or "application/octet-stream",
            )

        try:
            email.send(fail_silently=False)
        except Exception:
            logger.exception("Email sending failed.")
            return Response(
                {"error": "Email sending failed"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            {"detail": "Email sent successfully!"},
            status=status.HTTP_200_OK,
        )

    def _build_serializer_data(self, request):
        return {
            "subject": request.data.get("subject"),
            "message": request.data.get("message"),
            "sender_email": request.data.get("sender_email"),
            "recipient_email": request.data.get("recipient_email"),
            "recipients": self._extract_recipients(request),
            "attachments": self._extract_attachments(request),
        }

    def _extract_recipients(self, request):
        if hasattr(request.data, "getlist"):
            recipients = request.data.getlist("recipients")
            if not recipients:
                recipients = request.data.getlist("recipients[]")
            return recipients
        return request.data.get("recipients", [])

    def _extract_attachments(self, request):
        attachments = request.FILES.getlist("attachments")
        attachments.extend(request.FILES.getlist("attachments[]"))
        return attachments

    def _build_email_body(self, validated_data):
        recipients = json.dumps(
            validated_data.get("recipients", []),
            ensure_ascii=False,
        )
        return (
            f"From: {validated_data['sender_email']}\n\n"
            f"Requested recipient:\n{validated_data['recipient_email']}\n\n"
            f"Requested recipients list:\n{recipients}\n\n"
            f"Message:\n{validated_data['message']}"
        )
