
BOSS_PERMISSIONS = {
    "view_dashboard",
    "record_sale",
    "view_all_sales",
    "view_own_sales",
    "manage_customers",
    "manage_services",
    "manage_staff",
    "manage_settings",
    "view_reports",
    "view_all_receipts",
    "view_own_receipts",
    "manage_business",
    "manage_sync",
}

STAFF_PERMISSIONS = {
    "view_dashboard",
    "record_sale",
    "view_own_sales",
    "manage_customers",
    "view_own_receipts",
}


def get_permissions(role):
    if role == "boss":
        return BOSS_PERMISSIONS.copy()

    if role == "staff":
        return STAFF_PERMISSIONS.copy()

    return set()


def has_permission(role, permission):
    return permission in get_permissions(role)


def require_permission(role, permission):
    if not has_permission(role, permission):
        raise PermissionError(
            "You do not have permission to perform this action."
        )
    return True
