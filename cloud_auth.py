
from supabase_client import get_supabase_client


def register_boss(email, password, business_name):
    stage = "Preparing registration"

    try:
        email = email.strip().lower()
        business_name = business_name.strip()

        if not email or not password or not business_name:
            raise ValueError("Please complete all required fields.")

        if len(password) < 8:
            raise ValueError("Password must contain at least 8 characters.")

        stage = "Connecting to Supabase"
        client = get_supabase_client()

        stage = "Creating account"
        response = client.auth.sign_up({
            "email": email,
            "password": password
        })

        if not response.session:
            raise RuntimeError(
                "Account created. Check your email to confirm your "
                "account, then sign in."
            )

        stage = "Creating business"
        result = client.rpc(
            "create_business",
            {
                "p_business_name": business_name,
                "p_slogan": "WASH. SHINE. REPEAT."
            }
        ).execute()

        return {
            "user_id": response.user.id,
            "email": response.user.email,
            "role": "boss",
            "business_id": result.data
        }

    except Exception as ex:
        raise RuntimeError(
            f"Registration failed during [{stage}]: "
            f"{type(ex).__name__}: {ex}"
        ) from ex


def login_user(email, password):
    stage = "Preparing login"

    try:
        email = email.strip().lower()

        if not email or not password:
            raise ValueError("Email and password are required.")

        stage = "Connecting to Supabase"
        client = get_supabase_client()

        stage = "Authenticating account"
        response = client.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        if not response.user:
            raise PermissionError("Login failed.")

        stage = "Checking business membership"
        membership = (
            client.table("business_members")
            .select("business_id, role, active")
            .eq("user_id", response.user.id)
            .eq("active", True)
            .execute()
        )

        if not membership.data:
            stage = "Signing out account without membership"
            client.auth.sign_out()
            raise PermissionError(
                "No active business account was found."
            )

        account = membership.data[0]

        return {
            "user_id": response.user.id,
            "email": response.user.email,
            "business_id": account["business_id"],
            "role": account["role"]
        }

    except Exception as ex:
        raise RuntimeError(
            f"Login failed during [{stage}]: "
            f"{type(ex).__name__}: {ex}"
        ) from ex


def logout_user():
    client = get_supabase_client()
    client.auth.sign_out()


def get_current_session():
    client = get_supabase_client()
    return client.auth.get_session()
