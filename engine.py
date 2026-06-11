import storage
import validators
from models import DepositRequest, TransferRequest, User, UserRegistrationRequest

TRANSFER_FEE_RATE = 0.01


# ── SR 1.1 / 1.2 / 1.3 ──────────────────────────────────────────────────────

def register_user(data: UserRegistrationRequest) -> dict:
    """Validate and register a new user account with a starting balance of $0."""
    error = (
        validators.validate_unique_user_id(data.user_id)
        or validators.validate_age(data.age)
        or validators.validate_email(data.email)
    )
    if error:
        return {"error": error}

    user = User(
        user_id=data.user_id,
        name=data.name,
        email=data.email,
        age=data.age,
    )
    storage.add_user(user)
    return {"message": "Account created successfully", "user_id": user.user_id}


# ── SR 2.1 ──────────────────────────────────────────────────────────────────

def deposit(data: DepositRequest) -> dict:
    """Add funds to a user's wallet, enforcing the $5.00–$5,000.00 deposit limits."""
    error = (
        validators.validate_user_exists(data.user_id)
        or validators.validate_deposit_amount(data.amount)
    )
    if error:
        return {"error": error}

    user = storage.get_user(data.user_id)
    new_balance = user.balance + data.amount
    storage.update_balance(data.user_id, new_balance)
    return {"message": "Deposit successful", "new_balance": new_balance}


# ── SR 2.2 / 2.3 / 2.4 ──────────────────────────────────────────────────────

def transfer(data: TransferRequest) -> dict:
    """Transfer funds between two users, deducting a 1% processing fee from the sender."""
    error = (
        validators.validate_positive_amount(data.amount)
        or validators.validate_user_exists(data.sender_id)
        or validators.validate_user_exists(data.receiver_id)
    )
    if error:
        return {"error": error}

    fee = round(data.amount * TRANSFER_FEE_RATE, 2)
    total_deduction = round(data.amount + fee, 2)

    sender = storage.get_user(data.sender_id)
    if sender.balance < total_deduction:
        return {"error": "ERR_INSUFFICIENT_FUNDS"}

    receiver = storage.get_user(data.receiver_id)
    sender_new_balance = round(sender.balance - total_deduction, 2)
    receiver_new_balance = round(receiver.balance + data.amount, 2)

    storage.update_balance(data.sender_id, sender_new_balance)
    storage.update_balance(data.receiver_id, receiver_new_balance)

    return {
        "message": "Transfer successful",
        "amount_sent": data.amount,
        "fee": fee,
        "sender_new_balance": sender_new_balance,
        "receiver_new_balance": receiver_new_balance,
    }
