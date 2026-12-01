import time
import requests
from pathlib import Path
from dotenv import dotenv_values


# ==========================================
# LOAD ENVIRONMENT CONFIGURATION
# ==========================================

ENV_PATH = Path(__file__).resolve().parent / ".env"

config = dotenv_values(ENV_PATH)


# ==========================================
# OAUTH TOKEN CACHE
# ==========================================

_access_token = None
_token_expiry = 0
_next_auth_attempt = 0


# ==========================================
# GET AND CACHE ACCESS TOKEN
# ==========================================

def get_access_token():
    global _access_token
    global _token_expiry
    global _next_auth_attempt

    current_time = time.monotonic()

    # Reuse the existing token while it is valid
    if _access_token and current_time < _token_expiry:
        return _access_token

    # Respect authentication rate-limit cooldown
    remaining_wait = _next_auth_attempt - current_time

    if remaining_wait > 0:
        time.sleep(remaining_wait)

    print("Requesting new Camunda access token...")

    response = requests.post(
        config["CAMUNDA_OAUTH_URL"],
        data={
            "grant_type": "client_credentials",
            "client_id": config["CAMUNDA_CLIENT_ID"],
            "client_secret": config["CAMUNDA_CLIENT_SECRET"],
            "audience": config["CAMUNDA_TOKEN_AUDIENCE"]
        },
        timeout=30
    )

    # Handle authentication rate limiting
    if response.status_code == 429:
        try:
            retry_after = float(
                response.headers.get("Retry-After", "60")
            )
        except (ValueError, TypeError):
            retry_after = 60

        retry_after = max(60, retry_after)

        _next_auth_attempt = (
            time.monotonic() + retry_after
        )

        print(
            f"Authentication rate limited. "
            f"Next attempt in {retry_after:.0f} seconds."
        )

        response.raise_for_status()

    if response.status_code != 200:
        print("Authentication status:", response.status_code)

    response.raise_for_status()

    token_data = response.json()

    _access_token = token_data["access_token"]

    expires_in = int(token_data.get("expires_in", 300))

    # Refresh before the token actually expires
    safety_margin = min(60, expires_in * 0.1)

    _token_expiry = (
        time.monotonic()
        + max(0, expires_in - safety_margin)
    )

    _next_auth_attempt = 0

    print("Camunda access token cached successfully.")
    print(f"Token lifetime: {expires_in} seconds.")

    return _access_token


# ==========================================
# GET CAMUNDA REST API BASE URL
# ==========================================

def get_base_url():
    base_url = config["ZEEBE_REST_ADDRESS"].rstrip("/")

    if not base_url.endswith("/v2"):
        base_url += "/v2"

    return base_url


# ==========================================
# GET AUTHENTICATION HEADERS
# ==========================================

def get_headers():
    return {
        "Authorization": f"Bearer {get_access_token()}",
        "Content-Type": "application/json"
    }
