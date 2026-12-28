
import flet as ft

from cloud_auth import register_boss, login_user, logout_user
from cloud_data import (
    get_services,
    add_service,
    update_service,
    deactivate_service,
    get_customers,
    add_customer,
    create_cloud_sale,
    get_sales,
    get_my_sales,
)


APP_NAME = "CARWASH APP PREMIUM"
SLOGAN = "WASH. SHINE. REPEAT."

BLACK = "#202326"
DARK = "#30363B"
WHITE = "#FFFFFF"
GREY = "#737B82"
LIGHT_GREY = "#E8EAED"
BG = "#F4F6F7"
GREEN = "#16834A"
RED = "#C62828"


def main(page: ft.Page):
    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = BG
    page.padding = 0
    page.window_min_width = 320

    current_user = None
    business_id = None
    business_name = APP_NAME

    def notify(message, error=False):
        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(message, color=WHITE),
                bgcolor=RED if error else GREEN,
                duration=5000,
            )
        )

    def field(label, password=False):
        return ft.TextField(
            label=label,
            password=password,
            can_reveal_password=password,
            border_radius=10,
            border_color=LIGHT_GREY,
            focused_border_color=BLACK,
            bgcolor=WHITE,
        )

    # FIXED: Flet uses content, not text.
    def button(label, action, color=BLACK):
        return ft.FilledButton(
            content=ft.Text(label, color=WHITE),
            on_click=action,
            style=ft.ButtonStyle(
                bgcolor=color,
                color=WHITE,
                shape=ft.RoundedRectangleBorder(radius=10),
                padding=15,
            ),
        )

    def header(title, subtitle=""):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        title,
                        size=25,
                        weight=ft.FontWeight.BOLD,
                        color=WHITE,
                    ),
                    ft.Text(subtitle, size=12, color="#D9DDE0"),
                ],
                spacing=4,
            ),
            bgcolor=BLACK,
            padding=20,
            border_radius=ft.BorderRadius.only(
                bottom_left=18,
                bottom_right=18,
            ),
        )

    def card(content):
        return ft.Container(
            content=content,
            bgcolor=WHITE,
            padding=16,
            border_radius=14,
            border=ft.Border.all(1, LIGHT_GREY),
        )

    def input_page(title, controls):
        page.clean()
        page.add(
            ft.Column(
                [
                    header(title, SLOGAN),
                    ft.Container(
                        content=ft.Column(
                            controls,
                            spacing=14,
                            scroll=ft.ScrollMode.AUTO,
                        ),
                        padding=18,
                        expand=True,
                    ),
                ],
                spacing=0,
                expand=True,
            )
        )
        page.update()

    def show_login():
        email = field("Email address")
        password = field("Password", True)

        def do_login(e):
            nonlocal current_user, business_id

            try:
                user = login_user(
                    email.value or "",
                    password.value or "",
                )
                current_user = user
                business_id = user["business_id"]

                notify("Welcome back!")
                show_dashboard()

            except Exception as ex:
                notify(str(ex), True)

        def open_setup(e):
            show_first_boss_setup()

        input_page(
            "Welcome",
            [
                ft.Container(height=15),
                ft.Text(
                    APP_NAME,
                    size=27,
                    weight=ft.FontWeight.BOLD,
                    color=BLACK,
                ),
                ft.Text(SLOGAN, color=GREY),
                ft.Container(height=15),
                email,
                password,
                button("SIGN IN", do_login),
                ft.Divider(),
                ft.Text(
                    "Creating your business for the first time?",
                    color=GREY,
                ),
                button(
                    "CREATE FIRST BOSS ACCOUNT",
                    open_setup,
                    DARK,
                ),
            ],
        )

    def show_first_boss_setup():
        email = field("Boss email address")
        password = field("Password (minimum 8 characters)", True)
        business = field("Business name")

        def create_account(e):
            nonlocal current_user, business_id, business_name

            try:
                result = register_boss(
                    email.value or "",
                    password.value or "",
                    business.value or "",
                )

                current_user = {
                    "user_id": result["user_id"],
                    "email": result["email"],
                    "role": "boss",
                    "business_id": result["business_id"],
                }

                business_id = result["business_id"]
                business_name = business.value.strip()

                notify("Boss account and business created successfully.")
                show_dashboard()

            except Exception as ex:
                notify(str(ex), True)

        input_page(
            "First-time setup",
            [
                ft.Text(
                    "Create the first boss account for your business.",
                    color=GREY,
                ),
                email,
                password,
                business,
                button("CREATE BUSINESS", create_account),
                button(
                    "BACK TO LOGIN",
                    lambda e: show_login(),
                    DARK,
                ),
            ],
        )

    def require_boss():
        if not current_user or current_user.get("role") != "boss":
            notify("Boss permission required.", True)
            return False
        return True

    def show_dashboard():
        if not current_user:
            show_login()
            return

        role = current_user["role"]
        boss = role == "boss"

        menu = [
            button("HOME", lambda e: show_dashboard()),
            button("NEW SALE", lambda e: show_new_sale()),
            button("CUSTOMERS", lambda e: show_customers()),
            button("SALES HISTORY", lambda e: show_history()),
        ]

        if boss:
            menu.extend([
                button("MANAGE SERVICES", lambda e: show_services()),
                button("BUSINESS REPORTS", lambda e: show_reports()),
            ])

        menu.append(
            button("LOG OUT", lambda e: do_logout(), RED)
        )

        page.clean()
        page.add(
            ft.Column(
                [
                    header(
                        APP_NAME,
                        f"{business_name} • {role.upper()} PORTAL",
                    ),
                    ft.Container(
                        content=ft.Column(
                            [
                                card(
                                    ft.Column(
                                        [
                                            ft.Text(
                                                "Welcome",
                                                size=13,
                                                color=GREY,
                                            ),
                                            ft.Text(
                                                current_user["email"],
                                                size=18,
                                                weight=ft.FontWeight.BOLD,
                                                color=BLACK,
                                            ),
                                            ft.Text(
                                                "Boss dashboard"
                                                if boss
                                                else "Staff dashboard",
                                                color=GREEN,
                                            ),
                                        ],
                                        spacing=6,
                                    )
                                ),
                                ft.Text(
                                    "BUSINESS MENU",
                                    weight=ft.FontWeight.BOLD,
                                    color=GREY,
                                ),
                                *menu,
                            ],
                            spacing=12,
                            scroll=ft.ScrollMode.AUTO,
                        ),
                        padding=18,
                        expand=True,
                    ),
                ],
                spacing=0,
                expand=True,
            )
        )
        page.update()

    def show_new_sale():
        try:
            services = get_services(business_id)
            customers = get_customers(business_id)
        except Exception as ex:
            notify(str(ex), True)
            return

        if not services:
            notify("No active services are available.", True)
            return

        service_dropdown = ft.Dropdown(
            label="Choose service",
            options=[
                ft.dropdown.Option(
                    key=str(s["id"]),
                    text=f'{s["name"]} - R{s["price"]}',
                )
                for s in services
            ],
            border_radius=10,
        )

        customer_dropdown = ft.Dropdown(
            label="Customer (optional)",
            options=[
                ft.dropdown.Option(
                    key=str(c["id"]),
                    text=c["name"],
                )
                for c in customers
            ],
            border_radius=10,
        )

        paid = field("Amount received (R)")

        payment = ft.Dropdown(
            label="Payment method",
            value="Cash",
            options=[
                ft.dropdown.Option("Cash"),
                ft.dropdown.Option("Card"),
                ft.dropdown.Option("EFT"),
            ],
            border_radius=10,
        )

        def save_sale(e):
            try:
                if not service_dropdown.value:
                    raise ValueError("Please choose a service.")

                if not paid.value:
                    raise ValueError("Enter the amount received.")

                amount_paid = float(paid.value)

                selected_service = next(
                    s for s in services
                    if str(s["id"]) == service_dropdown.value
                )

                price = float(selected_service["price"])

                if amount_paid < price:
                    raise ValueError(
                        "Payment is less than the service price."
                    )

                customer_id = customer_dropdown.value or None

                sale_id = create_cloud_sale(
                    business_id=business_id,
                    service_id=service_dropdown.value,
                    amount_paid=amount_paid,
                    customer_id=customer_id,
                    payment_method=payment.value or "Cash",
                )

                change = amount_paid - price

                receipt = (
                    f"{business_name}\n"
                    f"{SLOGAN}\n"
                    f"------------------------------\n"
                    f"Receipt: {sale_id}\n"
                    f"Service: {selected_service['name']}\n"
                    f"Price: R{price:.2f}\n"
                    f"Paid: R{amount_paid:.2f}\n"
                    f"Change: R{change:.2f}\n"
                    f"Payment: {payment.value}\n"
                    f"Staff: {current_user['email']}\n"
                    f"------------------------------\n"
                    f"Thank you for visiting!"
                )

                def close_receipt(ev):
                    page.pop_dialog()
                    show_dashboard()

                page.show_dialog(
                    ft.AlertDialog(
                        title=ft.Text("Sale completed"),
                        content=ft.Text(receipt),
                        actions=[
                            ft.TextButton(
                                content=ft.Text("DONE"),
                                on_click=close_receipt,
                            )
                        ],
                    )
                )
                page.update()

            except Exception as ex:
                notify(str(ex), True)

        input_page(
            "New sale",
            [
                service_dropdown,
                customer_dropdown,
                paid,
                payment,
                button("COMPLETE SALE", save_sale, GREEN),
                button("BACK", lambda e: show_dashboard(), DARK),
            ],
        )

    def show_customers():
        try:
            customers = get_customers(business_id)
        except Exception as ex:
            notify(str(ex), True)
            return

        name = field("Customer name")
        phone = field("Phone number (optional)")
        registration = field("Vehicle registration")
        vehicle = field("Vehicle make / model")

        customer_list = []

        for customer in customers:
            customer_list.append(
                card(
                    ft.Column(
                        [
                            ft.Text(
                                customer["name"],
                                weight=ft.FontWeight.BOLD,
                                color=BLACK,
                            ),
                            ft.Text(
                                f"Registration: {customer.get('registration') or '-'}",
                                color=GREY,
                            ),
                            ft.Text(
                                f"Vehicle: {customer.get('vehicle') or '-'}",
                                color=GREY,
                            ),
                        ],
                        spacing=4,
                    )
                )
            )

        def save_customer(e):
            try:
                add_customer(
                    business_id,
                    name.value or "",
                    phone.value or "",
                    registration.value or "",
                    vehicle.value or "",
                )

                notify("Customer registered successfully.")
                show_customers()

            except Exception as ex:
                notify(str(ex), True)

        input_page(
            "Customers",
            [
                ft.Text(
                    "REGISTER CUSTOMER",
                    weight=ft.FontWeight.BOLD,
                ),
                name,
                phone,
                registration,
                vehicle,
                button("SAVE CUSTOMER", save_customer, GREEN),
                ft.Divider(),
                ft.Text(
                    "CUSTOMER RECORDS",
                    weight=ft.FontWeight.BOLD,
                ),
                *customer_list,
                button("BACK", lambda e: show_dashboard(), DARK),
            ],
        )

    def show_services():
        if not require_boss():
            return

        try:
            services = get_services(business_id)
        except Exception as ex:
            notify(str(ex), True)
            return

        name = field("Service name")
        price = field("Price (R)")

        service_cards = []

        for service in services:
            service_id = service["id"]

            service_name = field("Service name")
            service_name.value = service["name"]

            service_price = field("Price (R)")
            service_price.value = str(service["price"])

            def save_edit(
                e,
                sid=service_id,
                n=service_name,
                p=service_price,
            ):
                try:
                    update_service(
                        sid,
                        business_id,
                        n.value or "",
                        float(p.value),
                    )
                    notify("Service updated.")
                    show_services()

                except Exception as ex:
                    notify(str(ex), True)

            def deactivate(e, sid=service_id):
                try:
                    deactivate_service(sid, business_id)
                    notify("Service deactivated.")
                    show_services()

                except Exception as ex:
                    notify(str(ex), True)

            service_cards.append(
                card(
                    ft.Column(
                        [
                            service_name,
                            service_price,
                            button(
                                "SAVE CHANGES",
                                save_edit,
                                GREEN,
                            ),
                            button(
                                "DEACTIVATE SERVICE",
                                deactivate,
                                RED,
                            ),
                        ],
                        spacing=8,
                    )
                )
            )

        def save_service(e):
            try:
                add_service(
                    business_id,
                    name.value or "",
                    float(price.value),
                )

                notify("Service added.")
                show_services()

            except Exception as ex:
                notify(str(ex), True)

        input_page(
            "Manage services",
            [
                ft.Text(
                    "ADD NEW SERVICE",
                    weight=ft.FontWeight.BOLD,
                ),
                name,
                price,
                button("ADD SERVICE", save_service, GREEN),
                ft.Divider(),
                ft.Text(
                    "EXISTING SERVICES",
                    weight=ft.FontWeight.BOLD,
                ),
                *service_cards,
                button("BACK", lambda e: show_dashboard(), DARK),
            ],
        )

    def show_history():
        try:
            if current_user["role"] == "boss":
                sales = get_sales(business_id)
            else:
                sales = get_my_sales(
                    business_id,
                    current_user["user_id"],
                )

        except Exception as ex:
            notify(str(ex), True)
            return

        rows = []

        for sale in sales:
            rows.append(
                card(
                    ft.Column(
                        [
                            ft.Text(
                                sale["service_name"],
                                weight=ft.FontWeight.BOLD,
                                color=BLACK,
                            ),
                            ft.Text(
                                f"Amount: R{float(sale['amount']):.2f}",
                                color=GREY,
                            ),
                            ft.Text(
                                f"Payment: {sale['payment_method']}",
                                color=GREY,
                            ),
                            ft.Text(
                                f"Date: {sale['created_at']}",
                                color=GREY,
                            ),
                        ],
                        spacing=4,
                    )
                )
            )

        input_page(
            "Sales history",
            [
                ft.Text(
                    "All business sales"
                    if current_user["role"] == "boss"
                    else "Your sales",
                    color=GREY,
                ),
                *rows,
                button("BACK", lambda e: show_dashboard(), DARK),
            ],
        )

    def show_reports():
        if not require_boss():
            return

        try:
            sales = get_sales(business_id)

            total_revenue = sum(
                float(sale["amount"]) for sale in sales
            )
            total_cars = len(sales)

            report = card(
                ft.Column(
                    [
                        ft.Text(
                            "BUSINESS OVERVIEW",
                            weight=ft.FontWeight.BOLD,
                            color=BLACK,
                        ),
                        ft.Text(
                            f"Total revenue: R{total_revenue:.2f}",
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color=GREEN,
                        ),
                        ft.Text(
                            f"Total cars washed: {total_cars}",
                            size=16,
                            color=BLACK,
                        ),
                    ],
                    spacing=10,
                )
            )

            input_page(
                "Business reports",
                [
                    report,
                    button("BACK", lambda e: show_dashboard(), DARK),
                ],
            )

        except Exception as ex:
            notify(str(ex), True)

    def do_logout():
        nonlocal current_user, business_id

        try:
            logout_user()
        except Exception:
            pass

        current_user = None
        business_id = None

        notify("You have been logged out.")
        show_login()

    show_login()


if __name__ == "__main__":
    ft.run(main)
