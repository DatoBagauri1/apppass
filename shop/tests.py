from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class TriggerEmailViewTests(TestCase):
    def test_trigger_email_returns_required_settings(self):
        response = self.client.get(reverse("shop:trigger-email"))

        self.assertEqual(response.status_code, 400)
        self.assertIn("EMAIL_HOST_USER", response.json()["required_settings"])

    @override_settings(
        EMAIL_HOST_USER="sender@gmail.com",
        EMAIL_HOST_PASSWORD="gmail-app-password",
        DEFAULT_FROM_EMAIL="sender@gmail.com",
        SHOP_GMAIL_TRIGGER_RECIPIENT="other@example.com",
        SHOP_GMAIL_TRIGGER_SUBJECT="Simple subject",
        SHOP_GMAIL_TRIGGER_MESSAGE="Simple message",
    )
    def test_trigger_email_sends_email_to_configured_recipient(self):
        response = self.client.get(reverse("shop:trigger-email"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "success")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, "Simple subject")
        self.assertEqual(mail.outbox[0].from_email, "sender@gmail.com")
        self.assertEqual(mail.outbox[0].to, ["other@example.com"])
