"""The ticket workflow: Open -> In Progress -> Resolved."""

from enum import StrEnum


class Status(StrEnum):
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"


NEXT_STATUS = {
    Status.OPEN: Status.IN_PROGRESS,
    Status.IN_PROGRESS: Status.RESOLVED,
}


class InvalidTransition(Exception):
    pass


class InvalidNote(Exception):
    pass


def check_change(current: str, new: Status, note: str) -> None:
    """Raise an error unless a ticket may move from current to new with this note."""
    allowed = NEXT_STATUS.get(current)
    if new != allowed:
        message = f"A ticket cannot move from {current} to {new}."
        if allowed:
            message += f" The next status is {allowed}."
        raise InvalidTransition(message)

    if new == Status.RESOLVED and not note:
        raise InvalidNote("Enter a resolution note before resolving the ticket.")
    if new != Status.RESOLVED and note:
        raise InvalidNote("A resolution note is only accepted when resolving a ticket.")
