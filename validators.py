from rest_framework.exceptions import ValidationError

def validate_payment_payload(data):
    required_fields = ['order_id', 'amount', 'currency', 'idempotency_key']

    for field in required_fields:
        if field not in data:
            raise ValidationError(f"{field} is required")

    if data['amount'] <= 0:
        raise ValidationError("Amount must be greater than zero")
