from dataclasses import dataclass, field
from pydantic import BaseModel


# ── Internal domain object (lives in storage) ──────────────────────────────

@dataclass
class User:
    user_id: str
    name: str
    email: str
    age: int
    balance: float = field(default=0.0)


# ── API request schemas (FastAPI request bodies) ────────────────────────────

class UserRegistrationRequest(BaseModel):
    user_id: str
    name: str
    email: str
    age: int


class DepositRequest(BaseModel):
    user_id: str
    amount: float


class TransferRequest(BaseModel):
    sender_id: str
    receiver_id: str
    amount: float
