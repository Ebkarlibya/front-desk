#1-receive data 2-validate data 3-store data
import json
import frappe
from inn.inn_hotels.api.validations.reservation_validation import validate_reservation
@frappe.whitelist(methods=["POST"],allow_guest=False)
def receive_reservation():
    try:
        try:
            data = json.loads(frappe.request.data)
        except (ValueError,TypeError):
            frappe.local.response["http_status_code"] = 400
            return {"status": "error", "errors": ["Invalid JSON body"]}
        if not isinstance(data,dict):
            frappe.local.response["http_status_code"] = 400
            return {"status":"error","errors":["Body must be a json object"]}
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
    except Exception:
        frappe.local.response["http_status_code"] = 500
        return {"status": "error", "errors": ["Internal server error"]}



