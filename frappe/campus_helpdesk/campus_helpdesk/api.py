import frappe
from frappe import _
from frappe.utils import escape_html


class StatusConflictError(frappe.ValidationError):
    http_status_code = 409


@frappe.whitelist(methods=["POST"])
def change_status(ticket: str, expected_status: str, new_status: str, note: str | None = None):
    """Change a ticket's status and record the change in one transaction.

    Frappe commits once, after this function returns. If anything here raises,
    it rolls back the whole request, so the ticket and its history cannot
    disagree. Do not call frappe.db.commit() or catch errors in this function.
    """
    # The row lock makes a second request wait until this one is finished.
    doc = frappe.get_doc("HD Ticket", ticket, for_update=True)
    doc.check_permission("write")

    if doc.status != expected_status:
        frappe.throw(
            _("The ticket is now {0}. Refresh and try again.").format(doc.status),
            StatusConflictError,
        )

    # Helpdesk shows these fields as HTML and the note is plain text.
    note = escape_html((note or "").strip())
    doc.status = new_status
    if note:
        doc.resolution_details = note
    doc.save()

    # Agents can read history but not write it, so this is the only way in.
    history = frappe.get_doc(
        {
            "doctype": "Campus Ticket History",
            "ticket": doc.name,
            "from_status": expected_status,
            "to_status": new_status,
            "note": note,
        }
    ).insert(ignore_permissions=True)

    return {
        "ticket": doc.name,
        "from_status": history.from_status,
        "to_status": history.to_status,
        "note": history.note,
        "changed_at": history.creation,
    }
