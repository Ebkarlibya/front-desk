import frappe
from frappe.utils import getdate

def validate_reservation(data):
    errors = []
    errors.extend(validate_required_fields(data))
    errors.extend(validate_dates(data))
    return errors


def validate_required_fields(data):
    errors=[]
    meta = frappe.get_meta("Inn Guest Booking")
    for field in meta.fields:
        if field.reqd and not data.get(field.fieldname):
            errors.append(f"{field.fieldname} is required")
    return errors

def validate_dates(data):
    errors = []
    if data.get("start") and data.get("end"):
        try:

            if getdate(data["end"]) <= getdate(data["start"]):
                errors.append("end must be after start")
        except Exception:
            errors.append("start and end must be valid dates")
            
    return errors