
import flet as ft


CHARCOAL = "#202326"
GREEN = "#16834A"
RED = "#C62828"
WHITE = "#FFFFFF"


def show_notification(page, message, notification_type="info"):
    colors = {
        "success": GREEN,
        "error": RED,
        "warning": "#737B82",
        "info": CHARCOAL,
    }

    color = colors.get(notification_type, CHARCOAL)

    page.show_dialog(
        ft.SnackBar(
            content=ft.Text(
                message,
                color=WHITE,
            ),
            bgcolor=color,
            duration=5000,
            persist=False,
        )
    )
