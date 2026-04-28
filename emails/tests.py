from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APIClient


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    EMAIL_HOST_USER="smtp-user@example.com",
    EMAIL_HOST_PASSWORD="secret",
)
class SendEmailAPITests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.url = "/api/send-email/"
        self.base_payload = {
            "subject": "Test Email",
            "message": "ეს არის სატესტო წერილი",
            "sender_email": "test@gmail.com",
            "recipient_email": "anything@gmail.com",
        }

    def tearDown(self):
        cache.clear()

    def test_email_is_sent_only_to_fixed_recipient_with_attachments(self):
        file_one = SimpleUploadedFile(
            "one.txt",
            b"first file",
            content_type="text/plain",
        )
        file_two = SimpleUploadedFile(
            "two.txt",
            b"second file",
            content_type="text/plain",
        )

        response = self.client.post(
            self.url,
            data={
                **self.base_payload,
                "recipients": '["a@gmail.com", "b@gmail.com"]',
                "attachments": [file_one, file_two],
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"detail": "Email sent successfully!"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["giokhomaa@gmail.com"])
        self.assertEqual(mail.outbox[0].from_email, "smtp-user@example.com")
        self.assertEqual(len(mail.outbox[0].attachments), 2)
        self.assertIn("From: test@gmail.com", mail.outbox[0].body)
        self.assertIn("Requested recipient:\nanything@gmail.com", mail.outbox[0].body)
        self.assertIn(
            'Requested recipients list:\n["a@gmail.com", "b@gmail.com"]',
            mail.outbox[0].body,
        )
        self.assertIn("Message:\nეს არის სატესტო წერილი", mail.outbox[0].body)

    def test_invalid_payload_returns_expected_error_shape(self):
        response = self.client.post(
            self.url,
            data={"message": "Missing fields"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "Invalid data")
        self.assertIn("subject", response.json()["details"])
        self.assertIn("sender_email", response.json()["details"])
        self.assertIn("recipient_email", response.json()["details"])

    def test_send_email_endpoint_is_throttled_after_five_requests(self):
        for _ in range(5):
            response = self.client.post(self.url, data=self.base_payload, format="json")
            self.assertEqual(response.status_code, 200)

        response = self.client.post(self.url, data=self.base_payload, format="json")

        self.assertEqual(response.status_code, 429)
