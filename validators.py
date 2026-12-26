
import re


def validate_email(email):
    if not email:
        return False

    return bool(
        re.fullmatch(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            email.strip(),
        )
    )


def validate_customer_name(name):
    return bool(name and name.strip())


def validate_registration(registration):
    if not registration:
        return True

    registration = registration.strip().upper()

    return bool(
        re.fullmatch(
            r"[A-Z0-9 ]{4,12}",
            registration,
        )
    )


def validate_price(price):
    try:
        return float(price) > 0
    except (TypeError, ValueError):
        return False


def validate_payment(amount_paid, price):
    try:
        return float(amount_paid) >= float(price) > 0
    except (TypeError, ValueError):
        return False


def validate_vehicle(vehicle):
    return bool(vehicle and vehicle.strip())
