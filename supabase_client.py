
import os
from supabase import create_client, Client


_supabase_client = None


def get_supabase_config():
    url = os.getenv("SUPABASE_URL", "").strip()
    key = os.getenv("SUPABASE_PUBLISHABLE_KEY", "").strip()

    if not url or not key:
        return None

    if not url.startswith("https://"):
        return None

    return {
        "url": url,
        "key": key
    }


def is_cloud_configured():
    return get_supabase_config() is not None


def get_supabase_client() -> Client:
    global _supabase_client

    if _supabase_client is not None:
        return _supabase_client

    config = get_supabase_config()

    if not config:
        raise RuntimeError(
            "Supabase is not configured. Check application settings."
        )

    _supabase_client = create_client(
        config["url"],
        config["key"]
    )

    return _supabase_client


def reset_supabase_client():
    global _supabase_client
    _supabase_client = None
