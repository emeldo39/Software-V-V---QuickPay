"""
Black Box Integration Tests — API Endpoints
Tests the system purely through HTTP using FastAPI TestClient.
No knowledge of internal implementation is used.
Covers all EP & BVA cases forming the Task 1 Test Design Matrix.
"""


# ── POST /register (SR 1.1 / 1.2 / 1.3) ─────────────────────────────────────

class TestRegisterEndpoint:

    # TC-BB-01
    def test_valid_registration_returns_201(self, client):
        res = client.post("/register", json={
            "user_id": "alice", "name": "Alice Smith",
            "email": "alice@example.com", "age": 25
        })
        assert res.status_code == 201
        assert res.json()["user_id"] == "alice"

    # TC-BB-02
    def test_duplicate_user_id_returns_400(self, client):
        client.post("/register", json={
            "user_id": "alice", "name": "Alice Smith",
            "email": "alice@example.com", "age": 25
        })
        res = client.post("/register", json={
            "user_id": "alice", "name": "Clone",
            "email": "clone@example.com", "age": 22
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_DUPLICATE_USER"

    # TC-BB-03 — BVA: just below age boundary
    def test_age_17_rejected(self, client):
        res = client.post("/register", json={
            "user_id": "teen", "name": "Teen User",
            "email": "teen@example.com", "age": 17
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_AGE_RESTRICTED"

    # TC-BB-04 — BVA: exact age boundary
    def test_age_18_accepted(self, client):
        res = client.post("/register", json={
            "user_id": "young", "name": "Young User",
            "email": "young@example.com", "age": 18
        })
        assert res.status_code == 201

    # TC-BB-05 — BVA: just above age boundary
    def test_age_19_accepted(self, client):
        res = client.post("/register", json={
            "user_id": "user19", "name": "User Nineteen",
            "email": "user19@example.com", "age": 19
        })
        assert res.status_code == 201

    # TC-BB-06 — EP: invalid email — no @
    def test_email_no_at_symbol_rejected(self, client):
        res = client.post("/register", json={
            "user_id": "u1", "name": "User One",
            "email": "invalidemail.com", "age": 25
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_INVALID_EMAIL"

    # TC-BB-07 — EP: invalid email — multiple @
    def test_email_multiple_at_rejected(self, client):
        res = client.post("/register", json={
            "user_id": "u2", "name": "User Two",
            "email": "user@@example.com", "age": 25
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_INVALID_EMAIL"

    # TC-BB-08 — EP: invalid email — no dot after @
    def test_email_no_dot_after_at_rejected(self, client):
        res = client.post("/register", json={
            "user_id": "u3", "name": "User Three",
            "email": "user@nodot", "age": 25
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_INVALID_EMAIL"

    # TC-BB-09 — EP: valid email partition
    def test_valid_email_with_subdomain_accepted(self, client):
        res = client.post("/register", json={
            "user_id": "u4", "name": "User Four",
            "email": "user@mail.example.com", "age": 25
        })
        assert res.status_code == 201


# ── POST /deposit (SR 2.1) ────────────────────────────────────────────────────

class TestDepositEndpoint:

    # TC-BB-10
    def test_valid_deposit_returns_200(self, registered_client):
        res = registered_client.post("/deposit", json={
            "user_id": "alice", "amount": 500.00
        })
        assert res.status_code == 200
        assert res.json()["new_balance"] == 500.00

    # TC-BB-11 — BVA: just below minimum
    def test_amount_4_99_rejected(self, registered_client):
        res = registered_client.post("/deposit", json={
            "user_id": "alice", "amount": 4.99
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_DEPOSIT_LIMIT"

    # TC-BB-12 — BVA: exact minimum
    def test_amount_5_00_accepted(self, registered_client):
        res = registered_client.post("/deposit", json={
            "user_id": "alice", "amount": 5.00
        })
        assert res.status_code == 200
        assert res.json()["new_balance"] == 5.00

    # TC-BB-13 — BVA: just above minimum
    def test_amount_5_01_accepted(self, registered_client):
        res = registered_client.post("/deposit", json={
            "user_id": "alice", "amount": 5.01
        })
        assert res.status_code == 200

    # TC-BB-14 — BVA: just below maximum
    def test_amount_4999_99_accepted(self, registered_client):
        res = registered_client.post("/deposit", json={
            "user_id": "alice", "amount": 4999.99
        })
        assert res.status_code == 200

    # TC-BB-15 — BVA: exact maximum
    def test_amount_5000_00_accepted(self, registered_client):
        res = registered_client.post("/deposit", json={
            "user_id": "alice", "amount": 5000.00
        })
        assert res.status_code == 200
        assert res.json()["new_balance"] == 5000.00

    # TC-BB-16 — BVA: just above maximum
    def test_amount_5000_01_rejected(self, registered_client):
        res = registered_client.post("/deposit", json={
            "user_id": "alice", "amount": 5000.01
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_DEPOSIT_LIMIT"

    # TC-BB-17 — EP: unknown user
    def test_deposit_unknown_user_rejected(self, client):
        res = client.post("/deposit", json={
            "user_id": "ghost", "amount": 100.00
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_USER_NOT_FOUND"


# ── POST /transfer (SR 2.2 / 2.3 / 2.4) ─────────────────────────────────────

class TestTransferEndpoint:

    def fund_alice(self, registered_client, amount=500.00):
        registered_client.post("/deposit", json={"user_id": "alice", "amount": amount})

    # TC-BB-18
    def test_valid_transfer_returns_200(self, registered_client):
        self.fund_alice(registered_client)
        res = registered_client.post("/transfer", json={
            "sender_id": "alice", "receiver_id": "bob", "amount": 100.00
        })
        assert res.status_code == 200
        assert res.json()["message"] == "Transfer successful"

    # TC-BB-19 — SR 2.3: fee is exactly 1%
    def test_transfer_fee_is_one_percent(self, registered_client):
        self.fund_alice(registered_client)
        res = registered_client.post("/transfer", json={
            "sender_id": "alice", "receiver_id": "bob", "amount": 100.00
        })
        assert res.json()["fee"] == 1.00

    # TC-BB-20 — SR 2.3: sender deducted amount + fee
    def test_sender_deducted_amount_plus_fee(self, registered_client):
        self.fund_alice(registered_client)
        res = registered_client.post("/transfer", json={
            "sender_id": "alice", "receiver_id": "bob", "amount": 100.00
        })
        assert res.json()["sender_new_balance"] == 399.00

    # TC-BB-21 — SR 2.3: receiver gets exact amount
    def test_receiver_gets_exact_amount(self, registered_client):
        self.fund_alice(registered_client)
        res = registered_client.post("/transfer", json={
            "sender_id": "alice", "receiver_id": "bob", "amount": 100.00
        })
        assert res.json()["receiver_new_balance"] == 100.00

    # TC-BB-22 — SR 2.4: insufficient funds
    def test_insufficient_funds_rejected(self, registered_client):
        self.fund_alice(registered_client, amount=50.00)
        res = registered_client.post("/transfer", json={
            "sender_id": "alice", "receiver_id": "bob", "amount": 200.00
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_INSUFFICIENT_FUNDS"

    # TC-BB-23 — SR 2.4: balances unchanged on failure
    def test_balances_unchanged_on_insufficient_funds(self, registered_client):
        self.fund_alice(registered_client, amount=50.00)
        registered_client.post("/transfer", json={
            "sender_id": "alice", "receiver_id": "bob", "amount": 200.00
        })
        assert registered_client.get("/balance/alice").json()["balance"] == 50.00
        assert registered_client.get("/balance/bob").json()["balance"] == 0.00

    # TC-BB-24 — EP: unknown sender
    def test_unknown_sender_rejected(self, registered_client):
        res = registered_client.post("/transfer", json={
            "sender_id": "ghost", "receiver_id": "bob", "amount": 50.00
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_USER_NOT_FOUND"

    # TC-BB-25 — EP: unknown receiver
    def test_unknown_receiver_rejected(self, registered_client):
        self.fund_alice(registered_client)
        res = registered_client.post("/transfer", json={
            "sender_id": "alice", "receiver_id": "ghost", "amount": 50.00
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_USER_NOT_FOUND"

    # TC-BB-26 — edge case: negative amount
    def test_negative_transfer_amount_rejected(self, registered_client):
        self.fund_alice(registered_client)
        res = registered_client.post("/transfer", json={
            "sender_id": "alice", "receiver_id": "bob", "amount": -100.00
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_INVALID_AMOUNT"

    # TC-BB-27 — BVA: exact sufficient funds (amount + fee)
    def test_exact_sufficient_funds_accepted(self, registered_client):
        self.fund_alice(registered_client, amount=101.00)
        res = registered_client.post("/transfer", json={
            "sender_id": "alice", "receiver_id": "bob", "amount": 100.00
        })
        assert res.status_code == 200
        assert registered_client.get("/balance/alice").json()["balance"] == 0.00

    # TC-BB-28 — BVA: one cent short of sufficient funds
    def test_one_cent_short_rejected(self, registered_client):
        self.fund_alice(registered_client, amount=100.99)
        res = registered_client.post("/transfer", json={
            "sender_id": "alice", "receiver_id": "bob", "amount": 100.00
        })
        assert res.status_code == 400
        assert res.json()["error"] == "ERR_INSUFFICIENT_FUNDS"


# ── GET /balance (utility) ────────────────────────────────────────────────────

class TestBalanceEndpoint:

    # TC-BB-29
    def test_balance_returns_correct_value(self, registered_client):
        registered_client.post("/deposit", json={"user_id": "alice", "amount": 300.00})
        res = registered_client.get("/balance/alice")
        assert res.status_code == 200
        assert res.json()["balance"] == 300.00
        assert res.json()["user_id"] == "alice"

    # TC-BB-30
    def test_balance_unknown_user_returns_404(self, client):
        res = client.get("/balance/ghost")
        assert res.status_code == 404
        assert res.json()["error"] == "ERR_USER_NOT_FOUND"

    # TC-BB-31
    def test_balance_reflects_transfer_deduction(self, registered_client):
        registered_client.post("/deposit", json={"user_id": "alice", "amount": 500.00})
        registered_client.post("/transfer", json={
            "sender_id": "alice", "receiver_id": "bob", "amount": 100.00
        })
        res = registered_client.get("/balance/alice")
        assert res.json()["balance"] == 399.00
