"""What the API accepts from React and what it returns."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, StringConstraints

from .workflow import Status

# Spaces are removed first, so a value made only of spaces counts as missing.
# Frappe stores titles and emails in columns of 140 characters.
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=140)]
RequiredText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=5000)
]
Note = Annotated[str, StringConstraints(strip_whitespace=True, max_length=2000)]


class TicketCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "MATLAB does not open",
                "description": "It closes right after the splash screen.",
                "category": "Software and Licences",
                "requester_email": "asha@example.com",
            }
        }
    )

    title: Title
    description: RequiredText
    category: RequiredText
    requester_email: EmailStr


class StatusChange(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={"example": {"status": "In Progress", "note": ""}}
    )

    status: Status
    note: Note = ""


class TicketSummary(BaseModel):
    id: str
    title: str
    category: str | None
    # Not the Status enum: someone may set another status inside Helpdesk.
    status: str
    requester_email: str | None
    created_at: datetime


class TicketDetail(TicketSummary):
    description: str
    resolution_note: str | None
    next_status: Status | None


class TicketPage(BaseModel):
    items: list[TicketSummary]
    page: int
    has_more: bool


class HistoryEntry(BaseModel):
    from_status: str
    to_status: str
    note: str | None
    changed_at: datetime
