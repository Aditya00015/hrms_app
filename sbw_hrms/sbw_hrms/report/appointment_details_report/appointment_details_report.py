import frappe

def execute(filters=None):
    columns = [
        {
            "label": "Visitor Name",
            "fieldname": "visitor_name",  # Merged field for first and last name
            "fieldtype": "Data",
            "width": 200,
        },
        {
            "label": "Appointment With",
            "fieldname": "custom_appointmentwith",
            "fieldtype": "Data",
            # "options": "Employee",
            "width": 200,
        },
        {
            "label": "Scheduled From Time",
            "fieldname": "scheduled_time",
            "fieldtype": "Datetime",
            "width": 200,
        },
        {
            "label": "Scheduled To Time",
            "fieldname": "custom_scheduled_to_time",
            "fieldtype": "Datetime",
            "width": 200,
        },
        {
            "label": "Total Attendees",
            "fieldname": "total_attendee",
            "fieldtype": "Int",
            "width": 150,
        },
        {
            "label": "Attendee Names",
            "fieldname": "attendee_names",
            "fieldtype": "Data",
            "width": 200,
        },
        
        {
            "label": "",
            "fieldname": "view",
            "fieldtype": "Data",  # Use Data to format as a button in JS
            "width": 100,
        },
    ]

    filters_condition = {}
    if filters.get("from_date") and filters.get("to_date"):
        filters_condition["scheduled_time"] = [
            "between",
            [filters.get("from_date") + " 00:00:00", filters.get("to_date") + " 23:59:59"],
        ]
    if filters.get("employee"):
        filters_condition["custom_appointmentwith"] = filters.get("employee")

    appointments = frappe.get_all(
        "Appointment",
        filters=filters_condition,
        fields=[
            "name",
            "customer_name",
            "custom_last_name",  # Add the custom_last_name field
            "custom_appointmentwith",
            "scheduled_time",
            "custom_scheduled_to_time",
        ],
    )

    data = []
    for appointment in appointments:
        # Merge customer_name and custom_last_name
        visitor_name = f"{appointment['customer_name']} {appointment['custom_last_name']}".strip()

        user_name = frappe.db.get_value("Employee Appointment", appointment["custom_appointmentwith"], "user_name")
        attendees = frappe.get_all(
            "Attendees List",
            filters={"parent": appointment["name"]},
            fields=["first_name"],
        )

        attendee_names = ", ".join([attendee["first_name"] for attendee in attendees])
        total_attendee_count = len(attendees)

        data.append({
            "name": appointment["name"],  # Include the name field for proper URL generation
            "visitor_name": visitor_name,  # Merged name
            "custom_appointmentwith": user_name,
            "scheduled_time": appointment["scheduled_time"],
            "custom_scheduled_to_time": appointment["custom_scheduled_to_time"],
            "attendee_names": attendee_names,
            "total_attendee": total_attendee_count,
            "view": f"View/{appointment['name']}",  # Placeholder text for the button
        })

    return columns, data
