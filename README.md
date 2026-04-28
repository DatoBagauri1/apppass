# MZ_related_objects

## Email API

This project includes a Django REST Framework email API at `POST /api/send-email/`.

`EmailMessage` is used for sending email because the API supports multiple file attachments, and Django's `send_mail` helper is not a clean fit for attachment-heavy requests.
