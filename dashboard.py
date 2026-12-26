
from datetime import date
from permissions import require_permission


def get_dashboard_data(database, user):
    if not user:
        raise PermissionError("Please sign in first.")

    today = date.today().isoformat()

    if user["role"] == "boss":
        sales = database.get_sales()
    else:
        sales = database.get_sales(
            staff_email=user["email"]
        )

    todays_sales = [
        sale for sale in sales
        if sale["created_at"][:10] == today
    ]

    revenue = sum(
        float(sale["amount"])
        for sale in todays_sales
    )

    return {
        "date": today,
        "revenue": round(revenue, 2),
        "cars_washed": len(todays_sales),
        "sales_count": len(todays_sales),
    }


def get_business_overview(database, user):
    if not user:
        raise PermissionError("Please sign in first.")

    require_permission(user["role"], "view_reports")

    sales = database.get_sales()

    return {
        "total_sales": len(sales),
        "total_revenue": round(
            sum(float(sale["amount"]) for sale in sales),
            2,
        ),
    }
