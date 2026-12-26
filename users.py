
from auth import create_user, authenticate_user
from permissions import require_permission


def get_all_users(database):
    with database.connect() as db:
        rows = db.execute("""
            SELECT email, password_hash, role, active
            FROM staff
            ORDER BY email
        """).fetchall()

        return [dict(row) for row in rows]


def create_first_boss(database, email, password):
    users = get_all_users(database)

    if users:
        raise ValueError("A boss account has already been created.")

    user = create_user(email, password, "boss")

    with database.connect() as db:
        db.execute("""
            INSERT INTO staff (email, password_hash, role, active)
            VALUES (?, ?, ?, 1)
        """, (
            user["email"],
            user["password_hash"],
            user["role"],
        ))

    return True


def create_staff_account(database, current_user, email, password):
    if not current_user:
        raise PermissionError("Please sign in first.")

    require_permission(current_user["role"], "manage_staff")

    user = create_user(email, password, "staff")

    with database.connect() as db:
        db.execute("""
            INSERT INTO staff (email, password_hash, role, active)
            VALUES (?, ?, ?, 1)
        """, (
            user["email"],
            user["password_hash"],
            user["role"],
        ))

    return True


def login(database, email, password):
    users = get_all_users(database)

    return authenticate_user(email, password, users)
