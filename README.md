## Payment Module – Django & PostgreSQL (Raw SQL)
- Overview

This project implements a dummy payment gateway backend using Django, Django REST Framework, and PostgreSQL, focusing purely on backend logic, API design, data consistency, and transactional safety.

All database operations are implemented using raw SQL only — Django ORM and models are intentionally not used, as per the assignment requirement.

A lightweight HTML + JavaScript frontend is included to simulate payment requests from a client.

## Tech Stack
Language: Python 3.13
Backend Framework: Django, Django REST Framework
Database: PostgreSQL
Database Access: Raw SQL (No ORM)
Frontend: HTML + JavaScript (Fetch API)

##  Project Structure
payment_gateway/
│
├── manage.py
├── payment_gateway/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── payments/
│   ├── views.py
│   ├── db.py
│   ├── validators.py
│   └── urls.py
│
├── frontend/
│   └── index.html
│
├── requirements.txt
└── README.md

## Key Features

✅ Record a payment

✅ Update payment status (PENDING → SUCCESS / FAILED)

✅ Fetch all payments for an order

✅ Refund a payment (Bonus)

✅ Idempotency handling (safe retries)

✅ Only one successful payment per order

✅ Transactional consistency using database locks

✅ Proper validation and error handling

✅ Simple frontend to simulate client behavior


##  Core Design Decisions

Payments are created in PENDING state

Status updates are handled via a separate API

Idempotency key ensures duplicate retries do not create new payments

Row-level locking (FOR UPDATE) ensures concurrency safety

Business rules are enforced at the database + service layer

## Database Schema (Raw SQL)
CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL,
    amount NUMERIC(10,2) NOT NULL,
    currency VARCHAR(10) NOT NULL,
    status VARCHAR(20) NOT NULL,
    idempotency_key VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_order_id ON payments(order_id);

##  API Endpoints
1️⃣ Record Payment

POST /api/payments/

{
  "order_id": "ORD1001",
  "amount": 400,
  "currency": "INR",
  "idempotency_key": "key-123"
}


Response

{
  "message": "Payment recorded"
}

2️⃣ Update Payment Status

PUT /api/payments/{payment_id}/status/

{
  "status": "SUCCESS"
}

3️⃣ Fetch Payments for an Order

GET /api/orders/{order_id}/payments/

4️⃣ Refund Payment (Bonus)

POST /api/payments/{payment_id}/refund/

🔁 Idempotency & Duplicate Order Handling
Scenario	Result
Same request + same idempotency key	Existing payment returned
Same order + new idempotency key + SUCCESS payment exists	 409 Conflict
New order	 Payment allowed

# Frontend (Client Simulation)
A simple HTML + JavaScript frontend is provided to simulate a payment gateway UI.

## How to use:
Start Django server:
python manage.py runserver

Open:
frontend/index.html

Enter payment details
Click Pay
The frontend communicates with backend APIs using fetch().


## CORS Configuration
Since the frontend is opened via file://, CORS is enabled using django-cors-headers.
CORS_ALLOW_ALL_ORIGINS = True


## Testing
APIs tested using:
Django REST Framework UI
Browser-based frontend

## Test cases cover:
Happy paths
Validation failures
Idempotency
Duplicate order prevention
Concurrency safety


## Important Notes:

-No Django ORM
-No models or migrations
-Raw SQL only
-PostgreSQL used directly

## 📸 Screenshots
Screenshots demonstrating key flows are available in the `screenshots/` directory:
- Payment creation
- Status update to SUCCESS
- Duplicate order validation
- Database verification


## Conclusion
This project demonstrates a robust backend payment flow with real-world considerations such as idempotency, concurrency handling, transactional consistency, and clean API design, closely resembling how real payment gateways operate.