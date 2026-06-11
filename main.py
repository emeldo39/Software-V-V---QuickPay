from fastapi import FastAPI
from fastapi.responses import JSONResponse

import engine
import storage
from models import DepositRequest, TransferRequest, UserRegistrationRequest

app = FastAPI(title="QuickPay E-Wallet API")


# ── User Account Management ──────────────────────────────────────────────────

@app.post("/register", status_code=201)
def register(data: UserRegistrationRequest):
    result = engine.register_user(data)
    if "error" in result:
        return JSONResponse(status_code=400, content=result)
    return result


# ── Financial Transactions ───────────────────────────────────────────────────

@app.post("/deposit")
def deposit(data: DepositRequest):
    result = engine.deposit(data)
    if "error" in result:
        return JSONResponse(status_code=400, content=result)
    return result


@app.post("/transfer")
def transfer(data: TransferRequest):
    result = engine.transfer(data)
    if "error" in result:
        return JSONResponse(status_code=400, content=result)
    return result


# ── Balance Inquiry ──────────────────────────────────────────────────────────

@app.get("/balance/{user_id}")
def get_balance(user_id: str):
    user = storage.get_user(user_id)
    if user is None:
        return JSONResponse(status_code=404, content={"error": "ERR_USER_NOT_FOUND"})
    return {"user_id": user.user_id, "name": user.name, "balance": user.balance}
