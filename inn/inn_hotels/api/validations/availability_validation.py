import frappe
from frappe.utils import getdate

def validate_availability_request(params):
    errors = []
    for key in ("from","to","room_type"):
        if not params.get(key):
            errors.append(f"{key} is required")
    if params.get("from") and params.get("to"):
        try:
            if getdate(params["from"])>=getdate(params["to"]):
                errors.append("from must be before to")
        except Exception:
            errors.append("from and to must be valid dates")
    if params.get("room_type") and not frappe.db.exists(
        "Inn Room Type", params["room_type"]):
        errors.append("room_type not found")
    return errors