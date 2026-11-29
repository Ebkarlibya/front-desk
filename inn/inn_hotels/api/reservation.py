#1-receive data 2-validate data 3-store data
import json
import frappe
from frappe.utils import getdate
@frappe.whitelist(methods=["POST"],allow_guest=False)
def receive_reservation():
    data = json.loads(frappe.request.data)
    errors = validate_reservation(data)
    if errors:
        frappe.local.response["http_status_code"]=400
        return{"status": "error","errors":errors}
    #store data
    doc = frappe.get_doc({
        "doctype" : "Reservation Request",
        "requested_data": json.dumps(data),
        "status":"Validated",
    }).insert()
    frappe.local.response["http_status_code"] = 201
    return {"status":"received", "id" : doc.name}

def validate_reservation(data):
    errors=[]
    meta = frappe.get_meta("Inn Guest Booking")
    for field in meta.fields:
        if field.reqd and not data.get(field.fieldname):
            errors.append(f"{field.fieldname} is required")
    if data.get("start") and data.get("end"):
        if getdate(data["end"]) <= getdate(data["start"]):
            errors.append("end must be after start")
    return errors

