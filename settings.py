
from permissions import require_permission


DEFAULT_SETTINGS = {
    "business_name": "CARWASH APP PREMIUM",
    "slogan": "WASH. SHINE. REPEAT.",
    "currency": "ZAR",
    "currency_symbol": "R",
    "receipt_footer": "THANK YOU! VISIT US AGAIN.",
}


def get_default_settings():
    return DEFAULT_SETTINGS.copy()


def update_settings(user, current_settings, updates):
    if not user:
        raise PermissionError("Please sign in first.")

    require_permission(user["role"], "manage_settings")

    allowed_fields = set(DEFAULT_SETTINGS.keys())

    for key, value in updates.items():
        if key not in allowed_fields:
            raise ValueError(f"Setting not allowed: {key}")

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{key} cannot be empty.")

    new_settings = current_settings.copy()
    new_settings.update(updates)

    return new_settings
