
from permissions import require_permission


def add_service(database, user, name, price):
    if not user:
        raise PermissionError("Please sign in first.")

    require_permission(user["role"], "manage_services")

    if not name or not name.strip():
        raise ValueError("Service name is required.")

    price = float(price)

    if price <= 0:
        raise ValueError("Price must be greater than zero.")

    return database.add_service(
        name=name.strip(),
        price=round(price, 2),
    )


def get_services(database):
    return database.get_services()
