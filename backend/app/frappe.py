"""The only module that talks to Frappe."""

import json
from datetime import datetime
from zoneinfo import ZoneInfo

import httpx

from .config import settings
from .text import to_html, to_text, unescape_text
from .workflow import NEXT_STATUS

TICKET = "/api/resource/HD Ticket"
SUMMARY_FIELDS = ["name", "subject", "ticket_type", "status", "raised_by", "creation"]


class FrappeError(Exception):
    """Frappe could not complete the request."""


class FrappeTimeout(FrappeError):
    pass


class TicketNotFound(Exception):
    pass


class StatusConflict(Exception):
    """Someone else changed the ticket first."""


client = httpx.Client(
    base_url=settings.frappe_url,
    headers={
        "Authorization": f"token {settings.frappe_api_key}:"
        f"{settings.frappe_api_secret.get_secret_value()}",
        "Accept": "application/json",
    },
    timeout=15,
)


def _request(method: str, path: str, **kwargs):
    try:
        response = client.request(method, path, **kwargs)
    except httpx.TimeoutException as error:
        raise FrappeTimeout(
            "Frappe took too long to answer. Refresh to see the current state."
        ) from error
    except httpx.HTTPError as error:
        raise FrappeError("Frappe cannot be reached. Check that it is running.") from error

    if response.status_code in (401, 403):
        raise FrappeError("Frappe refused access. Check the API key in backend/.env.")
    if response.is_error:
        raise httpx.HTTPStatusError("", request=response.request, response=response)
    return response.json()


def _call(method: str, path: str, failure: str, **kwargs):
    """Send a request and turn Frappe's errors into ours."""
    try:
        return _request(method, path, **kwargs)
    except httpx.HTTPStatusError as error:
        if error.response.status_code == 404:
            raise TicketNotFound("This ticket does not exist.") from error
        if error.response.status_code == 409:
            raise StatusConflict(
                "Someone else changed this ticket. Refresh and try again."
            ) from error
        raise FrappeError(failure) from error


def _list(doctype: str, failure: str, **params) -> list[dict]:
    encoded = {k: json.dumps(v) if isinstance(v, list) else v for k, v in params.items()}
    return _call("GET", f"/api/resource/{doctype}", failure, params=encoded)["data"]


def _time(value: str) -> datetime:
    return datetime.fromisoformat(value).replace(tzinfo=ZoneInfo(settings.frappe_timezone))


def _summary(row: dict) -> dict:
    return {
        "id": str(row["name"]),
        "title": unescape_text(row["subject"]),
        "category": row.get("ticket_type"),
        "status": row["status"],
        "requester_email": row.get("raised_by"),
        "created_at": _time(row["creation"]),
    }


def _detail(row: dict) -> dict:
    return _summary(row) | {
        "description": to_text(row.get("description")),
        "resolution_note": to_text(row.get("resolution_details")) or None,
        "next_status": NEXT_STATUS.get(row["status"]),
    }


def check_connection() -> None:
    _call("GET", "/api/method/frappe.auth.get_logged_user", "Frappe is not ready.")


def list_categories() -> list[str]:
    rows = _list(
        "HD Ticket Type",
        "The categories could not be loaded.",
        filters=[["disabled", "=", 0], ["is_system", "=", 0]],
        order_by="name asc",
        limit_page_length=0,
    )
    return [row["name"] for row in rows]


def create_ticket(title: str, description: str, category: str, requester_email: str) -> dict:
    # Helpdesk gives every new ticket its default status, which is Open.
    body = {
        "subject": title,
        "description": to_html(description),
        "ticket_type": category,
        "raised_by": requester_email,
    }
    return _detail(_call("POST", TICKET, "The ticket was not saved.", json=body)["data"])


def list_tickets(status: str | None, category: str | None, page: int, size: int):
    filters = []
    if status:
        filters.append(["status", "=", status])
    if category:
        filters.append(["ticket_type", "=", category])

    # One extra row tells us whether there is another page.
    rows = _list(
        "HD Ticket",
        "The tickets could not be loaded.",
        fields=SUMMARY_FIELDS,
        filters=filters,
        order_by="creation desc",
        limit_start=(page - 1) * size,
        limit_page_length=size + 1,
    )
    return [_summary(row) for row in rows[:size]], len(rows) > size


def get_ticket(ticket_id: str) -> dict:
    return _detail(_call("GET", f"{TICKET}/{ticket_id}", "The ticket could not be loaded.")["data"])


def change_status(ticket_id: str, current: str, new: str, note: str) -> None:
    """Ask our Frappe app to save the status and its history together."""
    body = {
        "ticket": ticket_id,
        "expected_status": current,
        "new_status": new,
        "note": note,
    }
    _call(
        "POST",
        "/api/method/campus_helpdesk.api.change_status",
        "Frappe could not save the change. The ticket was not changed.",
        json=body,
    )


def get_history(ticket_id: str) -> list[dict]:
    rows = _list(
        "Campus Ticket History",
        "The history could not be loaded.",
        fields=["from_status", "to_status", "note", "creation"],
        filters=[["ticket", "=", ticket_id]],
        order_by="creation asc",
        limit_page_length=0,
    )
    return [
        {
            "from_status": row["from_status"],
            "to_status": row["to_status"],
            "note": unescape_text(row.get("note")) or None,
            "changed_at": _time(row["creation"]),
        }
        for row in rows
    ]
