# QuickPay E-Wallet API

A modular REST API backend for a digital micro-payment system, built with Python and FastAPI.

---

## Project Structure

```
quickpay/
├── main.py          # FastAPI app and route definitions
├── models.py        # Pydantic request schemas and User dataclass
├── storage.py       # In-memory data store
├── validators.py    # Input validation logic
├── engine.py        # Core business logic (registration, deposit, transfer)
└── README.md
```

---

## Requirements

- Python 3.10+
- FastAPI
- Uvicorn

---

## Installation

```bash
pip install fastapi uvicorn
```

---

## Running the Server

From inside the `quickpay/` directory:

```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`

Interactive docs (Swagger UI): `http://127.0.0.1:8000/docs`

---

## API Endpoints

### POST `/register` — Create a user account

**Request body:**
```json
{
  "user_id": "alice01",
  "name": "Alice Smith",
  "email": "alice@example.com",
  "age": 25
}
```

**Success response `201`:**
```json
{
  "message": "Account created successfully",
  "user_id": "alice01"
}
```

**Error — age under 18 `400`:**
```json
{ "error": "ERR_AGE_RESTRICTED" }
```

**Error — invalid email `400`:**
```json
{ "error": "ERR_INVALID_EMAIL" }
```

**Error — user ID already taken `400`:**
```json
{ "error": "ERR_DUPLICATE_USER" }
```

---

### POST `/deposit` — Add funds to a wallet

**Request body:**
```json
{
  "user_id": "alice01",
  "amount": 500.00
}
```

**Success response `200`:**
```json
{
  "message": "Deposit successful",
  "new_balance": 500.00
}
```

**Error — amount below $5.00 or above $5,000.00 `400`:**
```json
{ "error": "ERR_DEPOSIT_LIMIT" }
```

**Error — user not found `400`:**
```json
{ "error": "ERR_USER_NOT_FOUND" }
```

---

### POST `/transfer` — Transfer funds between users

**Request body:**
```json
{
  "sender_id": "alice01",
  "receiver_id": "bob02",
  "amount": 100.00
}
```

**Success response `200`:**
```json
{
  "message": "Transfer successful",
  "amount_sent": 100.00,
  "fee": 1.00,
  "sender_new_balance": 399.00,
  "receiver_new_balance": 100.00
}
```

> Sender is deducted `amount + 1% fee`. Receiver gets exactly `amount`.

**Error — zero or negative amount `400`:**
```json
{ "error": "ERR_INVALID_AMOUNT" }
```

**Error — insufficient funds `400`:**
```json
{ "error": "ERR_INSUFFICIENT_FUNDS" }
```

**Error — sender or receiver not found `400`:**
```json
{ "error": "ERR_USER_NOT_FOUND" }
```

---

### GET `/balance/{user_id}` — Check wallet balance

**Example:** `GET /balance/alice01`

**Success response `200`:**
```json
{
  "user_id": "alice01",
  "name": "Alice Smith",
  "balance": 399.00
}
```

**Error — user not found `404`:**
```json
{ "error": "ERR_USER_NOT_FOUND" }
```

---

## Error Code Reference

| Code | Trigger |
|------|---------|
| `ERR_AGE_RESTRICTED` | Registration attempted with age < 18 |
| `ERR_INVALID_EMAIL` | Email missing `@`, or no `.` after `@` |
| `ERR_DUPLICATE_USER` | User ID already registered |
| `ERR_DEPOSIT_LIMIT` | Deposit amount outside $5.00 – $5,000.00 |
| `ERR_INVALID_AMOUNT` | Transfer amount is zero or negative |
| `ERR_INSUFFICIENT_FUNDS` | Sender balance < transfer amount + 1% fee |
| `ERR_USER_NOT_FOUND` | Provided user ID does not exist |
