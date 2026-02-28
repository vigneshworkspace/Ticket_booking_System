import re
from uuid import UUID


def is_valid_email(email: str) -> bool:
    """Validate email format."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def is_valid_uuid(value: str) -> bool:
    """Validate UUID format."""
    try:
        UUID(str(value))
        return True
    except (ValueError, AttributeError):
        return False
