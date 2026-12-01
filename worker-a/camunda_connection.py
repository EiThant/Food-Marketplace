import requests
from dotenv import dotenv_values

config = dotenv_values(".env")


def get_access_token():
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

    if response.status_code != 200:
        print("Authentication status:", response.status_code)
        print("Authentication response:", response.text)

    response.raise_for_status()
    return response.json()["access_token"]


def get_base_url():
    base_url = config["ZEEBE_REST_ADDRESS"].rstrip("/")

    if not base_url.endswith("/v2"):
        base_url += "/v2"

    return base_url


def get_headers():
    return {
        "Authorization": f"Bearer {get_access_token()}",
        "Content-Type": "application/json"
    }