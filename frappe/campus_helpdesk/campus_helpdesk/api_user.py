import frappe

API_USER = "campus-api@example.com"


def create():
    """Create the Frappe user for the Python API and print its new key.

    It is a plain support agent, so the API never holds administrator access.
    Running this again replaces the old secret.
    """
    if frappe.db.exists("User", API_USER):
        user = frappe.get_doc("User", API_USER)
    else:
        user = frappe.get_doc(
            {
                "doctype": "User",
                "email": API_USER,
                "first_name": "Campus Helpdesk API",
                "send_welcome_email": 0,
            }
        ).insert()
        user.add_roles("Agent")

    secret = frappe.generate_hash(length=32)
    user.api_key = user.api_key or frappe.generate_hash(length=16)
    user.api_secret = secret
    user.save()

    print(f"FRAPPE_API_KEY={user.api_key}")
    print(f"FRAPPE_API_SECRET={secret}")
