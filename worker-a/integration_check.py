import requests
from dotenv import dotenv_values

config = dotenv_values(".env")

print("Connecting to Camunda...")

try:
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

    if response.status_code == 200:
        print("Authentication successful!")

        token = response.json()["access_token"]
        base_url = config["ZEEBE_REST_ADDRESS"].rstrip("/")
        if not base_url.endswith("/v2"):
            base_url += "/v2"

        result = requests.get(
            base_url + "/topology",
            headers={"Authorization": f"Bearer {token}"},
            timeout=30
        )

        if result.status_code == 200:
            print("Camunda API connection successful!")
        else:
            print("API connection status:", result.status_code)

    else:
        print("Authentication failed:", response.status_code)

except requests.RequestException:
    print("Network or connection error.")