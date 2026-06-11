import storage


# ── SR 1.2 ──────────────────────────────────────────────────────────────────

def validate_age(age: int) -> str | None:
    """Reject registration if the user is under 18 years old."""
    if age < 18:
        return "ERR_AGE_RESTRICTED"
    return None


# ── SR 1.3 ──────────────────────────────────────────────────────────────────

def validate_email(email: str) -> str | None:
    """Reject email if it does not contain exactly one @ with a . after it."""
    if email.count("@") != 1:
        return "ERR_INVALID_EMAIL"
    _, domain_part = email.split("@")
    if "." not in domain_part:
        return "ERR_INVALID_EMAIL"
    return None


# ── SR 1.1 (uniqueness) ─────────────────────────────────────────────────────

def validate_unique_user_id(user_id: str) -> str | None:
    """Reject registration if the user ID is already taken."""
    if storage.user_exists(user_id):
        return "ERR_DUPLICATE_USER"
    return None


# ── SR 2.1 ──────────────────────────────────────────────────────────────────

def validate_deposit_amount(amount: float) -> str | None:
    """Reject deposit if the amount is outside the $5.00–$5,000.00 range."""
    if amount < 5.00 or amount > 5000.00:
        return "ERR_DEPOSIT_LIMIT"
    return None


# ── SR 2.2 / 2.3 (edge-case guard) ──────────────────────────────────────────

def validate_positive_amount(amount: float) -> str | None:
    """Reject any transaction where the amount is zero or negative."""
    if amount <= 0:
        return "ERR_INVALID_AMOUNT"
    return None


# ── Used by SR 2.2 / 2.4 ────────────────────────────────────────────────────

def validate_user_exists(user_id: str) -> str | None:
    """Reject the operation if the given user ID is not registered."""
    if not storage.user_exists(user_id):
        return "ERR_USER_NOT_FOUND"
    return None
