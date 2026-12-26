
import flet as ft

from database import Database
from users import (
    get_all_users,
    create_first_boss,
    create_staff_account,
    login as authenticate,
)
from sales import create_sale
from customers import add_customer, get_customers
from services import add_service, get_services
from dashboard import get_dashboard_data
from receipts import generate_receipt
from security import LoginProtection
from notifications import show_notification

APP_NAME = "CARWASH APP PREMIUM"

CHARCOAL = "#202326"
DARK = "#30363B"
WHITE = "#FFFFFF"
GREY = "#737B82"
BACKGROUND = "#F4F6F7"
GREEN = "#16834A"
RED = "#C62828"


def main(page: ft.Page):

    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = BACKGROUND
    page.padding = 15
    page.scroll = ft.ScrollMode.AUTO

    database = Database()
    protection = LoginProtection()

    current_user = None

    # Add starter services on first launch.
    if not database.get_services():
        database.add_service("Small Car", 80)
        database.add_service("Big Car / SUV", 150)
        database.add_service("Taxi / Quantum", 200)

    def notify(message, kind="info"):
        show_notification(page, message, kind)

    def heading(title, subtitle=""):
        return ft.Column(
            controls=[
                ft.Text(
                    title,
                    size=25,
                    weight=ft.FontWeight.BOLD,
                    color=CHARCOAL,
                ),
                ft.Text(subtitle, size=13, color=GREY),
            ],
            spacing=4,
        )

    def button(label, action, color=CHARCOAL):
        return ft.FilledButton(
            content=ft.Text(label, color=WHITE),
            bgcolor=color,
            color=WHITE,
            on_click=action,
            height=48,
        )

    def field(label, password=False):
        return ft.TextField(
            label=label,
            password=password,
            can_reveal_password=password,
            border_radius=10,
            border_color=GREY,
            focused_border_color=CHARCOAL,
        )

    def show_screen(controls):
        page.clean()
        page.add(
            ft.SafeArea(
                content=ft.Column(
                    controls=controls,
                    spacing=14,
                    scroll=ft.ScrollMode.AUTO,
                ),
                expand=True,
            )
        )

    def brand_header():
        return ft.Column(
            controls=[
                ft.Text(
                    "CARWASH",
                    size=32,
                    weight=ft.FontWeight.BOLD,
                    color=CHARCOAL,
                ),
                ft.Text(
                    "APP PREMIUM",
                    size=17,
                    weight=ft.FontWeight.BOLD,
                    color=GREY,
                ),
                ft.Text(
                    "WASH. SHINE. REPEAT.",
                    size=11,
                    color=GREY,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=2,
        )

    # FIRST-TIME BOSS SETUP

    def setup_screen():

        email = field("Boss email address")
        password = field("Create password", True)
        confirm = field("Confirm password", True)

        def create_boss(e):
            if not email.value or not password.value:
                notify("Complete all required fields.", "error")
                return

            if password.value != confirm.value:
                notify("Passwords do not match.", "error")
                return

            try:
                create_first_boss(
                    database,
                    email.value,
                    password.value,
                )
                notify("Boss account created!", "success")
                login_screen()

            except Exception as error:
                notify(str(error), "error")

        show_screen([
            brand_header(),
            heading(
                "CREATE BOSS ACCOUNT",
                "Set up your business administrator account.",
            ),
            email,
            password,
            confirm,
            button("CREATE ACCOUNT", create_boss),
        ])

    # LOGIN

    def login_screen():

        email = field("Email address")
        password = field("Password", True)

        def sign_in(e):
            if not email.value or not password.value:
                notify("Enter your email and password.", "error")
                return

            if protection.is_locked(email.value):
                notify("Too many attempts. Please wait.", "error")
                return

            user = authenticate(
                database,
                email.value,
                password.value,
            )

            if not user:
                protection.record_failed_attempt(email.value)
                notify("Incorrect email or password.", "error")
                return

            protection.record_successful_login(email.value)

            nonlocal current_user
            current_user = user

            notify("Welcome back!", "success")
            dashboard_screen()

        show_screen([
            ft.Container(height=30),
            brand_header(),
            ft.Container(height=20),
            heading(
                "WELCOME BACK",
                "Sign in to your business account.",
            ),
            email,
            password,
            button("SIGN IN", sign_in),
            ft.Text(
                "Secure business access",
                size=12,
                color=GREY,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Text(
                "ENKOSI SOFTWARE DEVELOPERS",
                size=10,
                color=GREY,
                text_align=ft.TextAlign.CENTER,
            ),
        ])

    # DASHBOARD

    def dashboard_screen():

        if not current_user:
            login_screen()
            return

        data = get_dashboard_data(database, current_user)

        role = current_user["role"].upper()

        def stat_card(label, value):
            return ft.Container(
                padding=18,
                bgcolor=WHITE,
                border_radius=14,
                content=ft.Column(
                    controls=[
                        ft.Text(label, size=12, color=GREY),
                        ft.Text(
                            value,
                            size=24,
                            weight=ft.FontWeight.BOLD,
                            color=CHARCOAL,
                        ),
                    ],
                    spacing=6,
                ),
                expand=True,
            )

        controls = [
            ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text(
                                "CARWASH PREMIUM",
                                size=19,
                                weight=ft.FontWeight.BOLD,
                                color=CHARCOAL,
                            ),
                            ft.Text(
                                f"Welcome, {current_user['email']}",
                                size=12,
                                color=GREY,
                            ),
                        ],
                        expand=True,
                    ),
                    ft.Text(
                        role,
                        color=GREEN,
                        weight=ft.FontWeight.BOLD,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Divider(),
            heading("TODAY'S OVERVIEW", data["date"]),
            ft.Row(
                controls=[
                    stat_card(
                        "TODAY'S REVENUE",
                        f"R{data['revenue']:.2f}",
                    ),
                    stat_card(
                        "CARS WASHED",
                        str(data["cars_washed"]),
                    ),
                ],
            ),
            button("NEW SALE", lambda e: sale_screen()),
            button("CUSTOMERS", lambda e: customer_screen()),
            button("SALES HISTORY", lambda e: history_screen()),
        ]

        if current_user["role"] == "boss":
            controls.extend([
                button("MANAGE SERVICES", lambda e: services_screen()),
                button("MANAGE STAFF", lambda e: staff_screen()),
                button("BUSINESS REPORTS", lambda e: report_screen()),
            ])

        controls.append(
            button("LOG OUT", lambda e: logout(), RED)
        )

        show_screen(controls)

    # NEW SALE

    def sale_screen():

        # FIXED: database is now passed into get_services()
        services = get_services(database)

        service_field = ft.Dropdown(
            label="Choose service",
            options=[
                ft.dropdown.Option(
                    key=str(item["id"]),
                    text=f"{item['name']} - R{item['price']:.2f}",
                )
                for item in services
            ],
        )

        customer_field = field("Customer name (optional)")
        registration_field = field("Vehicle registration (optional)")
        paid_field = field("Amount paid")

        payment_field = ft.Dropdown(
            label="Payment method",
            options=[
                ft.dropdown.Option("Cash"),
                ft.dropdown.Option("Card"),
                ft.dropdown.Option("EFT"),
            ],
            value="Cash",
        )

        def save_sale(e):
            if not service_field.value:
                notify("Choose a service.", "error")
                return

            if not paid_field.value:
                notify("Enter the amount paid.", "error")
                return

            selected = next(
                (
                    item for item in services
                    if str(item["id"]) == service_field.value
                ),
                None,
            )

            if not selected:
                notify("Service not found.", "error")
                return

            try:
                customer_id = None

                if customer_field.value.strip():
                    customer_id = database.add_customer(
                        customer_field.value.strip(),
                        registration=registration_field.value or "",
                    )

                result = create_sale(
                    database,
                    current_user,
                    selected["name"],
                    selected["price"],
                    paid_field.value,
                    customer_id,
                    payment_field.value,
                )

                result["service_name"] = selected["name"]

                receipt = generate_receipt(result)

                show_screen([
                    heading("SALE COMPLETED", "Payment recorded successfully."),
                    ft.Container(
                        padding=15,
                        bgcolor=WHITE,
                        border_radius=12,
                        content=ft.Text(
                            receipt,
                            selectable=True,
                            font_family="monospace",
                        ),
                    ),
                    button("BACK TO DASHBOARD", lambda e: dashboard_screen()),
                ])

                notify(
                    f"Sale saved. Change: R{result['change']:.2f}",
                    "success",
                )

            except Exception as error:
                notify(str(error), "error")

        show_screen([
            heading("NEW SALE", "Record a car-wash payment."),
            service_field,
            customer_field,
            registration_field,
            paid_field,
            payment_field,
            button("SAVE SALE", save_sale),
            button("BACK", lambda e: dashboard_screen()),
        ])

    # CUSTOMERS

    def customer_screen():

        name = field("Customer name")
        phone = field("Customer phone (optional)")
        registration = field("Vehicle registration")
        vehicle = field("Vehicle make / model")

        def save_customer(e):
            try:
                add_customer(
                    database,
                    current_user,
                    name.value,
                    phone.value or "",
                    registration.value or "",
                    vehicle.value or "",
                )

                notify("Customer saved!", "success")
                customer_screen()

            except Exception as error:
                notify(str(error), "error")

        controls = [
            heading("CUSTOMERS", "Register a customer."),
            name,
            phone,
            registration,
            vehicle,
            button("SAVE CUSTOMER", save_customer),
        ]

        for customer in get_customers(database, current_user):
            controls.append(
                ft.Container(
                    padding=12,
                    bgcolor=WHITE,
                    border_radius=10,
                    content=ft.Column([
                        ft.Text(
                            customer["name"],
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Text(
                            customer.get("registration") or "No registration",
                            size=12,
                            color=GREY,
                        ),
                    ]),
                )
            )

        controls.append(
            button("BACK", lambda e: dashboard_screen())
        )

        show_screen(controls)

    # SERVICES

    def services_screen():

        name = field("Service name")
        price = field("Service price")

        def save_service(e):
            try:
                add_service(
                    database,
                    current_user,
                    name.value,
                    price.value,
                )

                notify("Service added!", "success")
                services_screen()

            except Exception as error:
                notify(str(error), "error")

        controls = [
            heading("SERVICES", "Manage business prices."),
            name,
            price,
            button("ADD SERVICE", save_service),
        ]

        # FIXED: database is now passed into get_services()
        for item in get_services(database):
            controls.append(
                ft.Container(
                    padding=12,
                    bgcolor=WHITE,
                    border_radius=10,
                    content=ft.Text(
                        f"{item['name']}  -  R{item['price']:.2f}"
                    ),
                )
            )

        controls.append(
            button("BACK", lambda e: dashboard_screen())
        )

        show_screen(controls)

    # SALES HISTORY

    def history_screen():

        sales = database.get_sales(
            None if current_user["role"] == "boss"
            else current_user["email"]
        )

        controls = [
            heading("SALES HISTORY", "Recorded car-wash transactions."),
        ]

        for sale in sales:
            controls.append(
                ft.Container(
                    padding=14,
                    bgcolor=WHITE,
                    border_radius=10,
                    content=ft.Column([
                        ft.Text(
                            sale["service_name"],
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Text(
                            f"Amount: R{sale['amount']:.2f}",
                        ),
                        ft.Text(
                            f"Staff: {sale['staff_email']}",
                            size=12,
                            color=GREY,
                        ),
                        ft.Text(
                            sale["created_at"],
                            size=11,
                            color=GREY,
                        ),
                    ]),
                )
            )

        if not sales:
            controls.append(ft.Text("No sales recorded yet."))

        controls.append(
            button("BACK", lambda e: dashboard_screen())
        )

        show_screen(controls)

    # STAFF MANAGEMENT

    def staff_screen():

        email = field("Staff email")
        password = field("Temporary password", True)

        def save_staff(e):
            try:
                create_staff_account(
                    database,
                    current_user,
                    email.value,
                    password.value,
                )

                notify("Staff account created!", "success")
                staff_screen()

            except Exception as error:
                notify(str(error), "error")

        controls = [
            heading("STAFF MANAGEMENT", "Create staff login accounts."),
            email,
            password,
            button("CREATE STAFF ACCOUNT", save_staff),
        ]

        for user in get_all_users(database):
            controls.append(
                ft.Container(
                    padding=12,
                    bgcolor=WHITE,
                    border_radius=10,
                    content=ft.Text(
                        f"{user['email']}  •  {user['role'].upper()}"
                    ),
                )
            )

        controls.append(
            button("BACK", lambda e: dashboard_screen())
        )

        show_screen(controls)

    # REPORTS

    def report_screen():

        data = get_dashboard_data(database, current_user)

        sales = database.get_sales()

        revenue = sum(float(item["amount"]) for item in sales)

        show_screen([
            heading("BUSINESS REPORTS", "All recorded transactions."),
            ft.Container(
                padding=20,
                bgcolor=WHITE,
                border_radius=14,
                content=ft.Column([
                    ft.Text("TOTAL REVENUE", color=GREY),
                    ft.Text(
                        f"R{revenue:.2f}",
                        size=27,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Divider(),
                    ft.Text(f"Total sales: {len(sales)}"),
                    ft.Text(f"Today's sales: {data['sales_count']}"),
                ]),
            ),
            button("BACK", lambda e: dashboard_screen()),
        ])

    # LOG OUT

    def logout():
        nonlocal current_user
        current_user = None
        login_screen()

    # START APPLICATION

    if not get_all_users(database):
        setup_screen()
    else:
        login_screen()


if __name__ == "__main__":
    ft.run(main)
