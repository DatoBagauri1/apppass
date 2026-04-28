from django.conf import settings
from django.core.mail import send_mail
from django.http import JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def trigger_email(request):
    from_email = settings.DEFAULT_FROM_EMAIL or settings.EMAIL_HOST_USER
    recipient = settings.SHOP_GMAIL_TRIGGER_RECIPIENT

    if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD or not recipient:
        return JsonResponse(
            {
                "status": "error",
                "message": "Fill in your Gmail settings before triggering this URL.",
                "required_settings": [
                    "EMAIL_HOST_USER",
                    "EMAIL_HOST_PASSWORD",
                    "SHOP_GMAIL_TRIGGER_RECIPIENT",
                ],
            },
            status=400,
        )

    try:
        sent_count = send_mail(
            subject=settings.SHOP_GMAIL_TRIGGER_SUBJECT,
            message=settings.SHOP_GMAIL_TRIGGER_MESSAGE,
            from_email=from_email,
            recipient_list=[recipient],
            fail_silently=False,
        )
    except Exception as exc:
        return JsonResponse(
            {
                "status": "error",
                "message": "Email send failed.",
                "details": str(exc),
            },
            status=500,
        )

    return JsonResponse(
        {
            "status": "success",
            "message": "Email sent successfully.",
            "sent_count": sent_count,
            "recipient": recipient,
            "from_email": from_email,
        }
    )
