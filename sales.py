
from permissions import require_permission


def calculate_change(amount_paid, price):
    amount_paid = float(amount_paid)
    price = float(price)

    if price < 0 or amount_paid < 0:
        raise ValueError("Amounts cannot be negative.")

    if amount_paid < price:
        raise ValueError("Payment is insufficient.")

    return round(amount_paid - price, 2)


def create_sale(
    database,
    user,
    service_name,
    price,
    amount_paid,
    customer_id=None,
    payment_method="Cash",
):
    if not user or not user.get("role"):
        raise PermissionError("Please sign in first.")

    require_permission(user["role"], "record_sale")

    change = calculate_change(amount_paid, price)

    sale_id = database.record_sale(
        staff_email=user["email"],
        service_name=service_name,
        amount=price,
        customer_id=customer_id,
        payment_method=payment_method,
    )

    return {
        "sale_id": sale_id,
        "price": round(float(price), 2),
        "paid": round(float(amount_paid), 2),
        "change": change,
        "payment_method": payment_method,
    }
