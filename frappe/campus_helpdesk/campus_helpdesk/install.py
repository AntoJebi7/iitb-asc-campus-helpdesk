import frappe

CATEGORIES = {
    "Login and Accounts": "Sign in, password and account access",
    "Network and Wi-Fi": "Campus network, Wi-Fi and VPN",
    "Software and Licences": "Installing, opening and licensing software",
    "Email": "Institute email",
    "Learning Portal": "Course pages, submissions and online exams",
}

# Helpdesk adds these by default. They are not campus categories.
UNUSED_TYPES = ("Question", "Bug", "Incident")


def after_install():
    add_in_progress_status()
    add_categories()
    disable_unused_types()


def add_in_progress_status():
    if frappe.db.exists("HD Ticket Status", "In Progress"):
        return
    frappe.get_doc(
        {
            "doctype": "HD Ticket Status",
            "label_agent": "In Progress",
            # Helpdesk treats every status in the Open category as unresolved.
            "category": "Open",
            "color": "Orange",
            "order": 2,
            "enabled": 1,
        }
    ).insert()


def add_categories():
    for name, description in CATEGORIES.items():
        if not frappe.db.exists("HD Ticket Type", name):
            frappe.get_doc(
                {"doctype": "HD Ticket Type", "name": name, "description": description}
            ).insert()


def disable_unused_types():
    for name in UNUSED_TYPES:
        if frappe.db.exists("HD Ticket Type", name):
            frappe.db.set_value("HD Ticket Type", name, "disabled", 1)
