from django.shortcuts import render

# Create your views here.
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from .db import fetch_one, execute, fetch_all
from .validators import validate_payment_payload


@api_view(['POST'])
def record_payment(request):
    data = request.data
    validate_payment_payload(data)

    with transaction.atomic():
        # Idempotency check
        existing = fetch_one(
            "SELECT id, status FROM payments WHERE idempotency_key = %s",
            [data['idempotency_key']]
        )
        if existing:
            return Response(
                {"payment_id": existing[0], "status": existing[1]},
                status=status.HTTP_200_OK
            )

        # Only one successful payment per order
        successful = fetch_one(
            "SELECT id FROM payments WHERE order_id = %s AND status = 'SUCCESS'",
            [data['order_id']]
        )
        if successful:
            return Response(
                {"error": "Order already has a successful payment"},
                status=status.HTTP_409_CONFLICT
            )

        execute(
            """
            INSERT INTO payments (order_id, amount, currency, status, idempotency_key)
            VALUES (%s, %s, %s, %s, %s)
            """,
            [
                data['order_id'],
                data['amount'],
                data['currency'],
                'PENDING',
                data['idempotency_key']
            ]
        )

    return Response({"message": "Payment recorded"}, status=status.HTTP_201_CREATED)

@api_view(['PUT'])
def update_payment_status(request, payment_id):
    new_status = request.data.get("status")

    if new_status not in ['SUCCESS', 'FAILED']:
        return Response(
            {"error": "Invalid status"},
            status=status.HTTP_400_BAD_REQUEST
        )

    with transaction.atomic():
        payment = fetch_one(
            "SELECT order_id, status FROM payments WHERE id = %s FOR UPDATE",
            [payment_id]
        )

        if not payment:
            return Response({"error": "Payment not found"}, status=404)

        if payment[1] == 'SUCCESS':
            return Response({"error": "Cannot update successful payment"}, status=409)

        execute(
            """
            UPDATE payments
            SET status = %s, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            """,
            [new_status, payment_id]
        )

    return Response({"message": "Payment status updated"})

@api_view(['GET'])
def fetch_payments_for_order(request, order_id):
    rows = fetch_all(
        """
        SELECT id, amount, currency, status, created_at
        FROM payments
        WHERE order_id = %s
        ORDER BY created_at DESC
        """,
        [order_id]
    )

    result = [
        {
            "payment_id": r[0],
            "amount": r[1],
            "currency": r[2],
            "status": r[3],
            "created_at": r[4],
        }
        for r in rows
    ]

    return Response(result)

@api_view(['POST'])
def refund_payment(request, payment_id):
    with transaction.atomic():
        payment = fetch_one(
            "SELECT status FROM payments WHERE id = %s FOR UPDATE",
            [payment_id]
        )

        if not payment:
            return Response({"error": "Payment not found"}, status=404)

        if payment[0] != 'SUCCESS':
            return Response(
                {"error": "Only successful payments can be refunded"},
                status=409
            )

        execute(
            """
            UPDATE payments
            SET status = 'REFUNDED', updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            """,
            [payment_id]
        )

    return Response({"message": "Payment refunded successfully"})
