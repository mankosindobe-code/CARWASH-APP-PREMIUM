
import flet as ft


APP_NAME = "CARWASH APP PREMIUM"

CHARCOAL = "#202326"
DARK = "#30363B"
WHITE = "#FFFFFF"
GREY = "#737B82"
BACKGROUND = "#F4F6F7"
RED = "#C62828"
GREEN = "#16834A"


def main(page: ft.Page):
    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = BACKGROUND
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO

    def notify(message, color=CHARCOAL):
        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(message, color=WHITE),
                bgcolor=color,
                duration=5000,
                persist=False,
            )
        )

    email = ft.TextField(
        label="Email address",
        hint_text="Enter your email",
        border_radius=12,
        border_color=GREY,
        focused_border_color=CHARCOAL,
        keyboard_type=ft.KeyboardType.EMAIL,
    )

    password = ft.TextField(
        label="Password",
        hint_text="Enter your password",
        password=True,
        can_reveal_password=True,
        border_radius=12,
        border_color=GREY,
        focused_border_color=CHARCOAL,
    )

    def login(e):
        if not email.value or not email.value.strip():
            notify("Please enter your email address.", RED)
            return

        if not password.value:
            notify("Please enter your password.", RED)
            return

        notify(
            "Login service is being connected. Please wait for setup.",
            DARK,
        )

    login_button = ft.FilledButton(
        content=ft.Text(
            "SIGN IN",
            weight=ft.FontWeight.BOLD,
            size=16,
        ),
        width=320,
        height=52,
        bgcolor=CHARCOAL,
        color=WHITE,
        on_click=login,
    )

    login_card = ft.Container(
        width=420,
        padding=25,
        bgcolor=WHITE,
        border_radius=20,
        content=ft.Column(
            controls=[
                ft.Text(
                    "WELCOME BACK",
                    size=23,
                    weight=ft.FontWeight.BOLD,
                    color=CHARCOAL,
                ),
                ft.Text(
                    "Sign in to your business account",
                    size=13,
                    color=GREY,
                ),
                ft.Container(height=12),
                email,
                password,
                ft.Container(height=5),
                login_button,
                ft.Text(
                    "Secure business access",
                    size=12,
                    color=GREY,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            spacing=16,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    page.add(
        ft.SafeArea(
            content=ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "CARWASH",
                            size=36,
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
                        ft.Container(height=25),
                        login_card,
                        ft.Container(height=20),
                        ft.Text(
                            "POWERED BY ENKOSI SOFTWARE DEVELOPERS",
                            size=10,
                            color=GREY,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=5,
                ),
            )
        )
    )


if __name__ == "__main__":
    ft.run(main)
