
from datetime import datetime


def generate_receipt(sale, business_name="CARWASH APP PREMIUM"):
    if not sale:
        raise ValueError("Sale information is missing.")

    receipt_number = sale.get("sale_id", "N/A")

    price = float(sale["price"])
    paid = float(sale["paid"])
    change = float(sale["change"])

    receipt = f"""
================================
       {business_name}
       WASH. SHINE. REPEAT.
================================

Receipt No: {receipt_number}
Date: {datetime.now().strftime("%d %B %Y")}
Time: {datetime.now().strftime("%H:%M:%S")}

--------------------------------
Service: {sale.get("service_name", "Car Wash")}
Payment: {sale.get("payment_method", "Cash")}
--------------------------------

Total:  R{price:.2f}
Paid:   R{paid:.2f}
Change: R{change:.2f}

================================
       THANK YOU!
       VISIT US AGAIN
================================
"""

    return receipt.strip()
