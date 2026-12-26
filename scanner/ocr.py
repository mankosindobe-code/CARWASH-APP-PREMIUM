
import re


def clean_ocr_text(text):
    if not text:
        return ""

    return " ".join(text.strip().split())


def extract_registration(text):
    """
    Extract a possible vehicle registration.
    The result must always be checked by the user.
    """
    if not text:
        return None

    cleaned = clean_ocr_text(text).upper()

    candidates = re.findall(
        r"\b[A-Z]{2,3}\s?\d{3,4}\s?[A-Z]{0,3}\b",
        cleaned,
    )

    if not candidates:
        return None

    return candidates[0]


def extract_vehicle_details(text):
    cleaned = clean_ocr_text(text)

    return {
        "registration": extract_registration(cleaned),
        "raw_text": cleaned,
        "verified": False,
    }


def confirm_vehicle_details(details, registration):
    if not registration or not registration.strip():
        raise ValueError("Please enter the registration.")

    details = details.copy()
    details["registration"] = registration.strip().upper()
    details["verified"] = True

    return details
