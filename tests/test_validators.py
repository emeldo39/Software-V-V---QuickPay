"""
White Box Unit Tests — validators.py
Targets every function and every branch in the validation layer.
"""
import pytest
import storage
import validators
from models import User


@pytest.fixture(autouse=True)
def reset_storage():
    """Clear the in-memory store before every test in this module."""
    storage.clear_all()


# ── validate_age (SR 1.2) ────────────────────────────────────────────────────

class TestValidateAge:

    # BVA — invalid partition
    def test_age_17_just_below_boundary(self):
        assert validators.validate_age(17) == "ERR_AGE_RESTRICTED"

    def test_age_0_minimum_possible(self):
        assert validators.validate_age(0) == "ERR_AGE_RESTRICTED"

    def test_age_negative_invalid(self):
        assert validators.validate_age(-1) == "ERR_AGE_RESTRICTED"

    # BVA — exact boundary
    def test_age_18_exact_boundary_accepted(self):
        assert validators.validate_age(18) is None

    # BVA — valid partition
    def test_age_19_just_above_boundary(self):
        assert validators.validate_age(19) is None

    def test_age_30_valid_midrange(self):
        assert validators.validate_age(30) is None

    def test_age_100_valid_upper(self):
        assert validators.validate_age(100) is None


# ── validate_email (SR 1.3) ──────────────────────────────────────────────────

class TestValidateEmail:

    # Valid partition
    def test_valid_email_standard(self):
        assert validators.validate_email("user@example.com") is None

    def test_valid_email_subdomain(self):
        assert validators.validate_email("user@mail.example.com") is None

    def test_valid_email_multiple_dots_after_at(self):
        assert validators.validate_email("user@sub.domain.com") is None

    # Invalid — no @ character
    def test_no_at_symbol(self):
        assert validators.validate_email("userexample.com") == "ERR_INVALID_EMAIL"

    # Invalid — multiple @ characters
    def test_multiple_at_symbols(self):
        assert validators.validate_email("user@@example.com") == "ERR_INVALID_EMAIL"

    def test_three_at_symbols(self):
        assert validators.validate_email("a@b@c.com") == "ERR_INVALID_EMAIL"

    # Invalid — no dot after @
    def test_no_dot_after_at(self):
        assert validators.validate_email("user@nodotdomain") == "ERR_INVALID_EMAIL"

    # Invalid — dot only before @
    def test_dot_before_at_only(self):
        assert validators.validate_email("user.name@nodot") == "ERR_INVALID_EMAIL"

    # Invalid — empty string
    def test_empty_string(self):
        assert validators.validate_email("") == "ERR_INVALID_EMAIL"

    # Invalid — @ at end with no domain
    def test_at_with_no_domain(self):
        assert validators.validate_email("user@") == "ERR_INVALID_EMAIL"


# ── validate_unique_user_id (SR 1.1) ─────────────────────────────────────────

class TestValidateUniqueUserId:

    def test_new_user_id_accepted(self):
        assert validators.validate_unique_user_id("new_user") is None

    def test_duplicate_user_id_rejected(self):
        storage.add_user(User("alice", "Alice", "alice@x.com", 25))
        assert validators.validate_unique_user_id("alice") == "ERR_DUPLICATE_USER"

    def test_different_id_not_duplicate(self):
        storage.add_user(User("alice", "Alice", "alice@x.com", 25))
        assert validators.validate_unique_user_id("bob") is None


# ── validate_deposit_amount (SR 2.1) ─────────────────────────────────────────

class TestValidateDepositAmount:

    # BVA — below minimum
    def test_amount_4_99_just_below_minimum(self):
        assert validators.validate_deposit_amount(4.99) == "ERR_DEPOSIT_LIMIT"

    def test_amount_zero_invalid(self):
        assert validators.validate_deposit_amount(0) == "ERR_DEPOSIT_LIMIT"

    def test_amount_negative_invalid(self):
        assert validators.validate_deposit_amount(-10) == "ERR_DEPOSIT_LIMIT"

    # BVA — exact minimum boundary
    def test_amount_5_00_exact_minimum_accepted(self):
        assert validators.validate_deposit_amount(5.00) is None

    # BVA — just above minimum
    def test_amount_5_01_just_above_minimum(self):
        assert validators.validate_deposit_amount(5.01) is None

    # Valid midrange
    def test_amount_500_midrange_valid(self):
        assert validators.validate_deposit_amount(500.00) is None

    # BVA — just below maximum
    def test_amount_4999_99_just_below_maximum(self):
        assert validators.validate_deposit_amount(4999.99) is None

    # BVA — exact maximum boundary
    def test_amount_5000_00_exact_maximum_accepted(self):
        assert validators.validate_deposit_amount(5000.00) is None

    # BVA — just above maximum
    def test_amount_5000_01_just_above_maximum(self):
        assert validators.validate_deposit_amount(5000.01) == "ERR_DEPOSIT_LIMIT"

    def test_amount_10000_far_above_maximum(self):
        assert validators.validate_deposit_amount(10000) == "ERR_DEPOSIT_LIMIT"


# ── validate_positive_amount (edge-case guard) ───────────────────────────────

class TestValidatePositiveAmount:

    def test_zero_rejected(self):
        assert validators.validate_positive_amount(0) == "ERR_INVALID_AMOUNT"

    def test_negative_rejected(self):
        assert validators.validate_positive_amount(-50) == "ERR_INVALID_AMOUNT"

    def test_positive_accepted(self):
        assert validators.validate_positive_amount(100) is None

    def test_small_positive_accepted(self):
        assert validators.validate_positive_amount(0.01) is None


# ── validate_user_exists (SR 2.2 / 2.4) ─────────────────────────────────────

class TestValidateUserExists:

    def test_existing_user_passes(self):
        storage.add_user(User("alice", "Alice", "alice@x.com", 25))
        assert validators.validate_user_exists("alice") is None

    def test_missing_user_rejected(self):
        assert validators.validate_user_exists("ghost") == "ERR_USER_NOT_FOUND"

    def test_after_clear_user_not_found(self):
        storage.add_user(User("alice", "Alice", "alice@x.com", 25))
        storage.clear_all()
        assert validators.validate_user_exists("alice") == "ERR_USER_NOT_FOUND"
