import json

from rest_framework import serializers


class SendEmailSerializer(serializers.Serializer):
    subject = serializers.CharField(max_length=255)
    message = serializers.CharField()
    sender_email = serializers.EmailField()
    recipient_email = serializers.EmailField()
    recipients = serializers.ListField(
        child=serializers.EmailField(),
        required=False,
        allow_empty=True,
        default=list,
    )
    attachments = serializers.ListField(
        child=serializers.FileField(),
        required=False,
        allow_empty=True,
        default=list,
        write_only=True,
    )

    def to_internal_value(self, data):
        normalized_data = dict(data)
        normalized_data["recipients"] = self._normalize_recipients(
            data.get("recipients", [])
        )
        normalized_data["attachments"] = data.get("attachments", [])
        return super().to_internal_value(normalized_data)

    def validate_recipients(self, value):
        return value or []

    @staticmethod
    def _normalize_recipients(value):
        if value in (None, ""):
            return []

        if isinstance(value, str):
            stripped_value = value.strip()
            if not stripped_value:
                return []
            try:
                parsed_value = json.loads(stripped_value)
            except json.JSONDecodeError:
                return [stripped_value]
            return parsed_value if isinstance(parsed_value, list) else [parsed_value]

        if isinstance(value, (list, tuple)):
            recipients = []
            for item in value:
                if item in (None, ""):
                    continue
                if isinstance(item, str):
                    stripped_item = item.strip()
                    if not stripped_item:
                        continue
                    if stripped_item.startswith("[") and stripped_item.endswith("]"):
                        try:
                            parsed_item = json.loads(stripped_item)
                        except json.JSONDecodeError:
                            recipients.append(stripped_item)
                        else:
                            if isinstance(parsed_item, list):
                                recipients.extend(parsed_item)
                            else:
                                recipients.append(parsed_item)
                        continue
                    recipients.append(stripped_item)
                    continue
                recipients.append(item)
            return recipients

        return [value]
