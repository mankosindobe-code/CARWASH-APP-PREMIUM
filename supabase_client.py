
import traceback

from supabase import create_client, Client
from supabase_config import SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY

_supabase_client = None


def get_supabase_config():
    url = SUPABASE_URL.strip()
    key = SUPABASE_PUBLISHABLE_KEY.strip()

    if not url or not key:
        return None

    if not url.startswith("https://"):
        return None

    if not key.startswith("sb_publishable_"):
        return None

    return {"url": url, "key": key}


def is_cloud_configured():
    return get_supabase_config() is not None


def get_supabase_client() -> Client:
    global _supabase_client

    if _supabase_client is not None:
        return _supabase_client

    try:
        config = get_supabase_config()

        if not config:
            raise RuntimeError("Supabase configuration is missing.")

        _supabase_client = create_client(
            config["url"],
            config["key"]
        )

        return _supabase_client

    except Exception:
        details = traceback.format_exc()
        raise RuntimeError(
            "SUPABASE CLIENT INITIALIZATION TRACEBACK:\n" + details
        )


def reset_supabase_client():
    global _supabase_client
    _supabase_client = None
