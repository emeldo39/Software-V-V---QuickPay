"""
White Box Unit Tests — engine.py
Targets every function and every branch in the core processing layer.
"""
import pytest
import storage
import engine
from models import DepositRequest, TransferRequest, User, UserRegistrationRequest


@pytest.fixture(autouse=True)
def reset_storage():
    """Clear the in-memory store before every test in this module."""
    storage.clear_all()


def make_registration(**kwargs) -> UserRegistrationRequest:
    defaults = {"user_id": "alice", "name": "Alice Smith",
                "email": "alice@example.com", "age": 25}
    return UserRegistrationRequest(**(defaults | kwargs))


def make_deposit(**kwargs) -> DepositRequest:
    defaults = {"user_id": "alice", "amount": 500.00}
    return DepositRequest(**(defaults | kwargs))


def make_transfer(**kwargs) -> TransferRequest:
    defaults = {"sender_id": "alice", "receiver_id": "bob", "amount": 100.00}
    return TransferRequest(**(defaults | kwargs))


def seed_user(user_id="alice", balance=0.0):
    """Add a user directly to storage for test setup."""
    storage.add_user(User(user_id, "Test User", f"{user_id}@x.com", 25, balance))


# ── register_user (SR 1.1 / 1.2 / 1.3) ─────────────────────────────────────

class TestRegisterUser:

    def test_valid_registration_succeeds(self):
        result = engine.register_user(make_registration())
        assert result["message"] == "Account created successfully"
        assert result["user_id"] == "alice"

    def test_user_stored_with_zero_balance(self):
        engine.register_user(make_registration())
        user = storage.get_user("alice")
        assert user is not None
        assert user.balance == 0.0

    def test_user_fields_stored_correctly(self):
        engine.register_user(make_registration())
        user = storage.get_user("alice")
        assert user.name == "Alice Smith"
        assert user.email == "alice@example.com"
        assert user.age == 25

    def test_duplicate_user_id_rejected(self):
        engine.register_user(make_registration())
        result = engine.register_user(make_registration())
        assert result["error"] == "ERR_DUPLICATE_USER"

    def test_underage_user_rejected(self):
        result = engine.register_user(make_registration(age=17))
        assert result["error"] == "ERR_AGE_RESTRICTED"

    def test_underage_user_not_stored(self):
        engine.register_user(make_registration(age=16))
        assert storage.get_user("alice") is None

    def test_invalid_email_rejected(self):
        result = engine.register_user(make_registration(email="bademail"))
        assert result["error"] == "ERR_INVALID_EMAIL"

    def test_invalid_email_not_stored(self):
        engine.register_user(make_registration(email="bademail"))
        assert storage.get_user("alice") is None

    def test_exact_boundary_age_18_accepted(self):
        result = engine.register_user(make_registration(age=18))
        assert "error" not in result

    def test_duplicate_checked_before_age(self):
        """Duplicate ID must be caught first — order of validation matters."""
        engine.register_user(make_registration())
        result = engine.register_user(make_registration(age=15))
        assert result["error"] == "ERR_DUPLICATE_USER"


# ── deposit (SR 2.1) ─────────────────────────────────────────────────────────

class TestDeposit:

    def test_valid_deposit_updates_balance(self):
        seed_user("alice", balance=0.0)
        result = engine.deposit(make_deposit(amount=500.00))
        assert result["message"] == "Deposit successful"
        assert result["new_balance"] == 500.00

    def test_deposit_accumulates_correctly(self):
        seed_user("alice", balance=200.00)
        result = engine.deposit(make_deposit(amount=300.00))
        assert result["new_balance"] == 500.00

    def test_deposit_unknown_user_rejected(self):
        result = engine.deposit(make_deposit(user_id="ghost"))
        assert result["error"] == "ERR_USER_NOT_FOUND"

    def test_deposit_below_minimum_rejected(self):
        seed_user("alice")
        result = engine.deposit(make_deposit(amount=4.99))
        assert result["error"] == "ERR_DEPOSIT_LIMIT"

    def test_deposit_above_maximum_rejected(self):
        seed_user("alice")
        result = engine.deposit(make_deposit(amount=5000.01))
        assert result["error"] == "ERR_DEPOSIT_LIMIT"

    def test_deposit_exact_minimum_accepted(self):
        seed_user("alice")
        result = engine.deposit(make_deposit(amount=5.00))
        assert result["new_balance"] == 5.00

    def test_deposit_exact_maximum_accepted(self):
        seed_user("alice")
        result = engine.deposit(make_deposit(amount=5000.00))
        assert result["new_balance"] == 5000.00

    def test_failed_deposit_does_not_change_balance(self):
        seed_user("alice", balance=100.00)
        engine.deposit(make_deposit(amount=4.99))
        assert storage.get_user("alice").balance == 100.00


# ── transfer (SR 2.2 / 2.3 / 2.4) ───────────────────────────────────────────

class TestTransfer:

    def setup_users(self, alice_balance=500.00, bob_balance=0.00):
        seed_user("alice", balance=alice_balance)
        seed_user("bob", balance=bob_balance)

    def test_valid_transfer_succeeds(self):
        self.setup_users(alice_balance=500.00)
        result = engine.transfer(make_transfer(amount=100.00))
        assert result["message"] == "Transfer successful"

    def test_sender_deducted_amount_plus_fee(self):
        self.setup_users(alice_balance=500.00)
        engine.transfer(make_transfer(amount=100.00))
        assert storage.get_user("alice").balance == 399.00

    def test_receiver_gets_exact_amount(self):
        self.setup_users(alice_balance=500.00)
        engine.transfer(make_transfer(amount=100.00))
        assert storage.get_user("bob").balance == 100.00

    def test_fee_is_one_percent(self):
        self.setup_users(alice_balance=500.00)
        result = engine.transfer(make_transfer(amount=100.00))
        assert result["fee"] == 1.00

    def test_fee_calculation_large_amount(self):
        self.setup_users(alice_balance=2000.00)
        result = engine.transfer(make_transfer(amount=1000.00))
        assert result["fee"] == 10.00

    def test_sender_not_found_rejected(self):
        seed_user("bob")
        result = engine.transfer(make_transfer(sender_id="ghost"))
        assert result["error"] == "ERR_USER_NOT_FOUND"

    def test_receiver_not_found_rejected(self):
        seed_user("alice", balance=500.00)
        result = engine.transfer(make_transfer(receiver_id="ghost"))
        assert result["error"] == "ERR_USER_NOT_FOUND"

    def test_insufficient_funds_rejected(self):
        self.setup_users(alice_balance=100.00)
        result = engine.transfer(make_transfer(amount=200.00))
        assert result["error"] == "ERR_INSUFFICIENT_FUNDS"

    def test_insufficient_funds_no_balance_change(self):
        self.setup_users(alice_balance=100.00, bob_balance=50.00)
        engine.transfer(make_transfer(amount=200.00))
        assert storage.get_user("alice").balance == 100.00
        assert storage.get_user("bob").balance == 50.00

    def test_negative_amount_rejected(self):
        self.setup_users()
        result = engine.transfer(make_transfer(amount=-50.00))
        assert result["error"] == "ERR_INVALID_AMOUNT"

    def test_zero_amount_rejected(self):
        self.setup_users()
        result = engine.transfer(make_transfer(amount=0))
        assert result["error"] == "ERR_INVALID_AMOUNT"

    def test_exact_sufficient_funds_accepted(self):
        """Transfer succeeds when balance equals exactly amount + fee."""
        self.setup_users(alice_balance=101.00)
        result = engine.transfer(make_transfer(amount=100.00))
        assert result["message"] == "Transfer successful"
        assert storage.get_user("alice").balance == 0.00

    def test_one_cent_below_sufficient_rejected(self):
        """Transfer fails when balance is one cent short of amount + fee."""
        self.setup_users(alice_balance=100.99)
        result = engine.transfer(make_transfer(amount=100.00))
        assert result["error"] == "ERR_INSUFFICIENT_FUNDS"

    def test_response_contains_new_balances(self):
        self.setup_users(alice_balance=500.00, bob_balance=200.00)
        result = engine.transfer(make_transfer(amount=100.00))
        assert result["sender_new_balance"] == 399.00
        assert result["receiver_new_balance"] == 300.00
