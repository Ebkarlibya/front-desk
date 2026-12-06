import frappe
from frappe.utils import date_diff
from inn.inn_hotels.doctype.inn_room_booking.inn_room_booking import get_room_book_list
from inn.inn_hotels.api.validations.availability_validation import (
    validate_availability_request,
)


@frappe.whitelist(methods=["GET"], allow_guest=False)
def check_availability():
    try:

        params = frappe.form_dict
        errors = validate_availability_request(params)
        if errors:
            frappe.local.response["http_status_code"] = 400
            return {"status": "error", "errors": errors}
       
        from_date = params["from"]
        to_date = params["to"]
        room_type = params["room_type"]
        nights = date_diff(to_date, from_date)
       #1-all rooms of the requested type
        rooms = frappe.get_all(
            "Inn Room",filters={"room_type":room_type},fields=["name"]
        )

        #2-rooms booked or blocked in this period
        booked = set() 
        for row in get_room_book_list({"start": from_date, "end": to_date, "reference_name": "new"}):
            booked.add(row[0])
        #3-available rooms
        available_rooms = []
        for room in rooms:
            if room.name not in booked:
                available_rooms.append(room)

        #4-rate
        rates=get_rates(room_type,nights)

        return {
            "from": from_date,
            "to":to_date,
            "nights":nights,
            "room_type": room_type,
            "available_rooms":available_rooms,
            "rates": rates
        }
    except Exception:
        frappe.local.response["http_status_code"] = 500
        return {"status": "error", "errors": ["Internal server error"]}

def get_rates(room_type,nights):
    result = []
    for rate in frappe.get_all("Inn Room Rate",filters={"room_type":room_type},fields=["name", "room_rate", "breakfast_rate", "total_rate"],):
        result.append(
            {
            "rate_name":rate.name,
            "room_only_per_night": rate.room_rate,
            "breakfast_per_night": rate.breakfast_rate,
            "total_per_night": rate.total_rate,
            "total_for_stay": rate.total_rate * nights,
            }
        )
    return result
     


