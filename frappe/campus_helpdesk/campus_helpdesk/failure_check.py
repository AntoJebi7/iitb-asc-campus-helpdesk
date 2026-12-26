"""Make history writes fail on purpose, to check that the ticket is not changed.

It uses a Frappe Server Script, so change_status itself has no test switch.
"""

import frappe

SCRIPT = "Fail Campus Ticket History"


def enable():
    disable()
    frappe.get_doc(
        {
            "doctype": "Server Script",
            "name": SCRIPT,
            "script_type": "DocType Event",
            "reference_doctype": "Campus Ticket History",
            "doctype_event": "Before Insert",
            "script": "frappe.throw('Simulated history failure')",
        }
    ).insert()
    print("History writes now fail. Run disable when you are done.")


def disable():
    frappe.delete_doc("Server Script", SCRIPT, ignore_missing=True)
    print("History writes work normally.")
