
import os


def get_supabase_config():
    url = os.getenv("SUPABASE_URL", "").strip()
    anon_key = os.getenv("SUPABASE_ANON_KEY", "").strip()

    if not url or not anon_key:
        return None

    if not url.startswith("https://"):
        raise ValueError("Invalid Supabase URL.")

    return {
        "url": url,
        "key": anon_key,
    }


def is_cloud_configured():
    return get_supabase_config() is not None
