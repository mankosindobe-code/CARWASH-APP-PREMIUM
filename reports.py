
from datetime import date, datetime
from permissions import require_permission


def get_daily_report(database, user, report_date=None):
    if not user:
        raise PermissionError("Please sign in first.")

    require_permission(user["role"], "view_reports")

    if report_date is None:
        report_date = date.today()

    if isinstance(report_date, date):
        report_date = report_date.isoformat()

    sales = database.get_sales()

    daily_sales = []

    for sale in sales:
        sale_date = sale["created_at"][:10]

        if sale_date == report_date:
            daily_sales.append(sale)

    total_revenue = sum(
        float(sale["amount"]) for sale in daily_sales
    )

    return {
        "date": report_date,
        "total_sales": len(daily_sales),
        "cars_washed": len(daily_sales),
        "total_revenue": round(total_revenue, 2),
        "sales": daily_sales,
    }


def get_monthly_report(database, user, year=None, month=None):
    if not user:
        raise PermissionError("Please sign in first.")

    require_permission(user["role"], "view_reports")

    now = date.today()
    year = year or now.year
    month = month or now.month

    sales = database.get_sales()

    monthly_sales = [
        sale for sale in sales
        if datetime.strptime(
            sale["created_at"], "%Y-%m-%d %H:%M:%S"
        ).year == year
        and datetime.strptime(
            sale["created_at"], "%Y-%m-%d %H:%M:%S"
        ).month == month
    ]

    return {
        "year": year,
        "month": month,
        "total_sales": len(monthly_sales),
        "total_revenue": round(
            sum(float(sale["amount"]) for sale in monthly_sales),
            2,
        ),
        "sales": monthly_sales,
    }
