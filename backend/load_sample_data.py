"""Load fictional tickets through the running API, so each one gets a real history.

Run from the backend folder:  python load_sample_data.py
Running it again skips tickets whose title already exists.
"""

import sys

import httpx

API = "http://127.0.0.1:8001/api"

# Title, description, category, requester, resolution note.
# A note of None leaves the ticket Open and "" leaves it In Progress.
TICKETS = [
    (
        "Cannot log in after password change",
        "I changed my password yesterday. The lab computers still refuse it.",
        "Login and Accounts",
        "asha@example.com",
        "Synced the new password to the lab computers. Asha confirmed the login works.",
    ),
    (
        "MATLAB says the licence has expired",
        "MATLAB closes with a licence error on every computer in Lab 2.",
        "Software and Licences",
        "ravi@example.com",
        "Renewed the licence on the server and restarted MATLAB on two computers.",
    ),
    (
        "Wi-Fi drops in the library",
        "The connection drops every few minutes on the second floor.",
        "Network and Wi-Fi",
        "meera@example.com",
        "",
    ),
    (
        "Assignment upload stops at 90 percent",
        "Uploading a 20 MB PDF stops near the end.\nI tried two browsers.",
        "Learning Portal",
        "john@example.com",
        "",
    ),
    (
        "Not receiving department emails",
        "I joined the department last week but get none of the group emails.",
        "Email",
        "fatima@example.com",
        None,
    ),
    (
        "Need access to the statistics software",
        "My project needs the statistics package on my office computer.",
        "Software and Licences",
        "kiran@example.com",
        None,
    ),
]


def send(client: httpx.Client, method: str, path: str, **kwargs):
    response = client.request(method, path, **kwargs)
    if response.is_error:
        sys.exit(f"{method} {path} failed: {response.text}")
    return response.json()


def existing_titles(client: httpx.Client) -> set[str]:
    titles, page = set(), 1
    while True:
        result = send(client, "GET", "/tickets", params={"page": page, "page_size": 100})
        titles.update(ticket["title"] for ticket in result["items"])
        if not result["has_more"]:
            return titles
        page += 1


def main() -> None:
    with httpx.Client(base_url=API, timeout=60) as client:
        existing = existing_titles(client)
        for title, description, category, email, note in TICKETS:
            if title in existing:
                print(f"Skipped  {title}")
                continue

            ticket = send(
                client,
                "POST",
                "/tickets",
                json={
                    "title": title,
                    "description": description,
                    "category": category,
                    "requester_email": email,
                },
            )
            path = f"/tickets/{ticket['id']}/status"
            if note is not None:
                ticket = send(client, "POST", path, json={"status": "In Progress"})
            if note:
                ticket = send(client, "POST", path, json={"status": "Resolved", "note": note})
            print(f"Created  {title} ({ticket['status']})")


if __name__ == "__main__":
    try:
        main()
    except httpx.HTTPError as error:
        sys.exit(f"The Python API cannot be reached at {API}. Start it first. ({error})")
