
from supabase_client import get_supabase_client


def _client():
    return get_supabase_client()


def get_services(business_id):
    response = (
        _client()
        .table("services")
        .select("*")
        .eq("business_id", business_id)
        .eq("active", True)
        .order("name")
        .execute()
    )
    return response.data or []


def add_service(business_id, name, price):
    name = name.strip()
    price = float(price)

    if not name:
        raise ValueError("Service name is required.")

    if price <= 0:
        raise ValueError("Price must be greater than zero.")

    response = (
        _client()
        .table("services")
        .insert({
            "business_id": business_id,
            "name": name,
            "price": round(price, 2),
            "active": True
        })
        .execute()
    )
    return response.data[0]


def update_service(service_id, business_id, name, price):
    name = name.strip()
    price = float(price)

    if not name or price <= 0:
        raise ValueError("Enter a valid service name and price.")

    response = (
        _client()
        .table("services")
        .update({
            "name": name,
            "price": round(price, 2)
        })
        .eq("id", service_id)
        .eq("business_id", business_id)
        .execute()
    )
    return response.data


def deactivate_service(service_id, business_id):
    response = (
        _client()
        .table("services")
        .update({"active": False})
        .eq("id", service_id)
        .eq("business_id", business_id)
        .execute()
    )
    return response.data


def get_customers(business_id):
    response = (
        _client()
        .table("customers")
        .select("*")
        .eq("business_id", business_id)
        .order("created_at", desc=True)
        .execute()
    )
    return response.data or []


def add_customer(business_id, name, phone="", registration="", vehicle=""):
    name = name.strip()

    if not name:
        raise ValueError("Customer name is required.")

    response = (
        _client()
        .table("customers")
        .insert({
            "business_id": business_id,
            "name": name,
            "phone": phone.strip(),
            "registration": registration.strip(),
            "vehicle": vehicle.strip()
        })
        .execute()
    )
    return response.data[0]


def create_cloud_sale(
    business_id,
    service_id,
    amount_paid,
    customer_id=None,
    payment_method="Cash"
):
    amount_paid = round(float(amount_paid), 2)

    if amount_paid < 0:
        raise ValueError("Payment cannot be negative.")

    response = _client().rpc(
        "create_sale",
        {
            "p_business_id": business_id,
            "p_service_id": service_id,
            "p_customer_id": customer_id,
            "p_amount_paid": amount_paid,
            "p_payment_method": payment_method
        }
    ).execute()

    return response.data


def get_sales(business_id):
    response = (
        _client()
        .table("sales")
        .select("*")
        .eq("business_id", business_id)
        .order("created_at", desc=True)
        .execute()
    )
    return response.data or []


def get_my_sales(business_id, staff_user_id):
    response = (
        _client()
        .table("sales")
        .select("*")
        .eq("business_id", business_id)
        .eq("staff_user_id", staff_user_id)
        .order("created_at", desc=True)
        .execute()
    )
    return response.data or []
