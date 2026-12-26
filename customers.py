
from permissions import require_permission


def add_customer(database, user, name, phone="", registration="", vehicle=""):
    if not user:
        raise PermissionError("Please sign in first.")

    require_permission(user["role"], "manage_customers")

    if not name or not name.strip():
        raise ValueError("Customer name is required.")

    return database.add_customer(
        name=name.strip(),
        phone=phone.strip(),
        registration=registration.strip().upper(),
        vehicle=vehicle.strip(),
    )


def get_customers(database, user):
    if not user:
        raise PermissionError("Please sign in first.")

    require_permission(user["role"], "manage_customers")

    return database.get_customers()
