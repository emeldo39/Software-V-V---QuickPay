from models import User

_users: dict[str, User] = {}


def add_user(user: User) -> None:
    _users[user.user_id] = user


def get_user(user_id: str) -> User | None:
    return _users.get(user_id)


def user_exists(user_id: str) -> bool:
    return user_id in _users


def update_balance(user_id: str, new_balance: float) -> None:
    _users[user_id].balance = new_balance


def clear_all() -> None:
    """Reset the store — used by the test suite to isolate each test."""
    _users.clear()
