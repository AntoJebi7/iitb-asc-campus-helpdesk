"""The API that React uses. Every ticket request goes through here to Frappe."""

from typing import Annotated

from fastapi import FastAPI, Path, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from . import frappe
from .schemas import (
    HistoryEntry,
    StatusChange,
    TicketCreate,
    TicketDetail,
    TicketPage,
)
from .workflow import InvalidNote, InvalidTransition, Status, check_change

app = FastAPI(title="Campus Helpdesk API", version="1.0.0")

# Only digits, so an ID can never change the path sent to Frappe.
TicketId = Annotated[str, Path(pattern=r"^\d{1,18}$")]


class UnknownCategory(Exception):
    pass


def error(status_code: int, message: str, fields: dict[str, str] | None = None):
    return JSONResponse({"message": message, "fields": fields or {}}, status_code)


@app.exception_handler(RequestValidationError)
def invalid_request(request: Request, exc: RequestValidationError):
    fields = {}
    for item in exc.errors():
        name = str(item["loc"][-1])
        blank = isinstance(item["input"], str) and not item["input"].strip()
        if blank or item["type"] == "missing":
            fields[name] = "This field is required."
        elif name == "requester_email":
            fields[name] = "Enter a valid email address."
        else:
            fields[name] = item["msg"]
    return error(422, "Check the highlighted fields.", fields)


@app.exception_handler(UnknownCategory)
def unknown_category(request: Request, exc: UnknownCategory):
    return error(422, "Check the highlighted fields.", {"category": str(exc)})


@app.exception_handler(InvalidNote)
def invalid_note(request: Request, exc: InvalidNote):
    return error(422, str(exc), {"note": str(exc)})


@app.exception_handler(InvalidTransition)
@app.exception_handler(frappe.StatusConflict)
def conflict(request: Request, exc: Exception):
    return error(409, str(exc))


@app.exception_handler(frappe.TicketNotFound)
def not_found(request: Request, exc: frappe.TicketNotFound):
    return error(404, str(exc))


@app.exception_handler(frappe.FrappeError)
def frappe_failed(request: Request, exc: frappe.FrappeError):
    return error(504 if isinstance(exc, frappe.FrappeTimeout) else 502, str(exc))


@app.get("/api/health")
def health() -> dict[str, str]:
    frappe.check_connection()
    return {"api": "ok", "frappe": "ok"}


@app.get("/api/categories")
def categories() -> list[str]:
    return frappe.list_categories()


@app.post("/api/tickets", status_code=201)
def create_ticket(ticket: TicketCreate) -> TicketDetail:
    if ticket.category not in frappe.list_categories():
        raise UnknownCategory("Choose a category from the list.")
    return frappe.create_ticket(**ticket.model_dump())


@app.get("/api/tickets")
def list_tickets(
    status: Status | None = None,
    category: str | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> TicketPage:
    items, has_more = frappe.list_tickets(status, category, page, page_size)
    return {"items": items, "page": page, "has_more": has_more}


@app.get("/api/tickets/{ticket_id}")
def get_ticket(ticket_id: TicketId) -> TicketDetail:
    return frappe.get_ticket(ticket_id)


@app.post("/api/tickets/{ticket_id}/status")
def change_status(ticket_id: TicketId, change: StatusChange) -> TicketDetail:
    current = frappe.get_ticket(ticket_id)["status"]
    check_change(current, change.status, change.note)
    # Frappe checks `current` again under a lock, in case it changed meanwhile.
    frappe.change_status(ticket_id, current, change.status, change.note)
    return frappe.get_ticket(ticket_id)


@app.get("/api/tickets/{ticket_id}/history")
def get_history(ticket_id: TicketId) -> list[HistoryEntry]:
    frappe.get_ticket(ticket_id)  # An unknown ticket is a 404, not an empty history.
    return frappe.get_history(ticket_id)
