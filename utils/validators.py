import re


def validate_email_text(email):
    return bool(re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", email))


def validate_id(value, field_name="ID"):
    """Validate and return integer ID or None if invalid."""
    if not value.isdigit():
        print(f"Invalid {field_name}.")
        return None
    return int(value)


def validate_password_strength(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit."
    if not re.search(r"[^A-Za-z0-9]", password):
        return False, "Password must contain at least one special character."
    return True, ""


def password_constraints_text():
    lines = [
        "Password must include:",
        "✓ At least 8 characters",
        "✓ At least 1 uppercase letter",
        "✓ At least 1 digit",
        "✓ At least 1 special character",
    ]
    return "\n".join(lines)