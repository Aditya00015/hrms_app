import frappe
from erpnext.crm.doctype.appointment.appointment import Appointment
from frappe.utils import getdate, nowdate, get_time
from frappe import _

class customAppointment(Appointment):
    def validate(self):
        # self.check_schedule_date()
        self.check_rfid_availability() 
        # self.validate_appointment()
        self.check_employee_availability()
        self.check_slot_availability()
        self.merge_customer_and_employee()


    def after_insert(self):
        self.validate_appointment()
        
        

    def validate_appointment(self):
        # Create Contact for Parent if custom_search_by_contact is empty
        if not self.custom_search_by_contact:
            contact_name = create_new_contact({
                "first_name": self.customer_name,
                "last_name": self.custom_last_name,
                "gender": self.custom_gender,
                "email_id": self.customer_email,
                "phone": self.customer_phone_number,
            })
            # self.custom_search_by_contact = contact_name
            self.save()

        # Loop through child table rows to create Contact if search_by_contact is empty
        if self.custom_attendees_list:
            for attendee in self.custom_attendees_list:
                if not attendee.search_by_contact:
                    
                    contact_name = create_new_contact({
                        "first_name": attendee.first_name,
                        "last_name": attendee.last_name,
                        "gender": attendee.gender,
                        "email_id": attendee.email,
                        "phone": attendee.phone_number,
                    })
                    # attendee.search_by_contact = contact_name

            self.save()
      



    
    def merge_customer_and_employee(self):
        if self.customer_name and self.custom_appointmentwith:
            full_name = frappe.db.get_value("Employee Appointment", self.custom_appointmentwith, "user_name")
            self.custom_visitor_employee = f"{self.customer_name} - {full_name}"

    def check_rfid_availability(self):
        if not self.custom_rfid_no:
            return

        existing_appointments = frappe.get_all(
            "Appointment",
            filters={
                "custom_rfid_no": self.custom_rfid_no,
                "name": ["!=", self.name],  
            },
            fields=["name", "custom_visitor_checkout"]
        )

        for appointment in existing_appointments:
            if not appointment.get("custom_visitor_checkout"):
                frappe.throw(
                    _("The RFID Card is already assigned to an Visitor").format(self.custom_rfid_no)
                )

    # @frappe.whitelist()
    # def custom_scheduled_to_time(self):
    #     if self.scheduled_time and self.custom_scheduled_to_time:
    #         # Convert both datetime fields to dates for comparison
    #         scheduled_date = getdate(self.scheduled_time)
    #         custom_scheduled_date = getdate(self.custom_scheduled_to_time)

    #         # Validate that both dates are the same
    #         if scheduled_date != custom_scheduled_date:
    #             frappe.throw(_("Scheduled From and To Time must be on the same date."))

        # return {"message": "Dates validated successfully."}


        # Get today's date
        # today_date = getdate(nowdate())

        # if self.scheduled_time:
        #     scheduled_date = getdate(self.scheduled_time)

        #     if scheduled_date != today_date:
        #         # Set status to "Scheduled" if not today's date
        #         self.status = "Scheduled"
        #     else:
        #         # Set status to "Open" for today's appointments
        #         self.status = "Open"

    @frappe.whitelist()
    def validate_employee_and_slots(self):

        # Call validation methods
        self.check_employee_availability()
        self.check_slot_availability()
        # return {"message": "Validation passed successfully."}



    def check_employee_availability(self):
        if self.custom_appointmentwith:
            # Fetch the linked employee record
            employee = frappe.get_doc("Employee Appointment", self.custom_appointmentwith)

            if not (employee.from_time and employee.to_time):
                frappe.throw(_("The employee's availability times are not set."))

            # Convert employee availability to time objects
            employee_from_time = get_time(employee.from_time)
            employee_to_time = get_time(employee.to_time)

            # Convert appointment times to time objects
            appointment_from_time = get_time(self.scheduled_time)
            appointment_to_time = get_time(self.custom_scheduled_to_time)

            # Validate the appointment times against employee availability
            if not (employee_from_time <= appointment_from_time <= employee_to_time):
                frappe.throw(_("The Scheduled Time must be within the employee's availability."))

            if not (employee_from_time <= appointment_to_time <= employee_to_time):
                frappe.throw(_("The Custom Scheduled To Time must be within the employee's availability."))

    def check_slot_availability(self):
        if self.custom_appointmentwith and self.scheduled_time and self.custom_scheduled_to_time:
            # Check if another appointment overlaps with the same employee and time range
            overlapping_appointment = frappe.db.exists(
                "Appointment",
                {
                    "custom_appointmentwith": self.custom_appointmentwith,
                    "name": ["!=", self.name],  # Exclude the current appointment if editing
                    # "docstatus": 1,  # Ensure only submitted appointments are considered
                    "scheduled_time": ("<", self.custom_scheduled_to_time),
                    "custom_scheduled_to_time": (">", self.scheduled_time),
                },
            )

            if overlapping_appointment:
                frappe.throw(
                    _("This slot is already booked. Please select a different time slot.")
                )






def create_new_contact(contact_data):
    # Prepare the contact document
    contact = frappe.get_doc({
        "doctype": "Contact",
        "first_name": contact_data.get("first_name"),
        "last_name": contact_data.get("last_name"),
        "gender": contact_data.get("gender") or "",  
        "email_ids": [
            {
                "email_id": contact_data.get("email_id"),
                "is_primary": 1,  
            }
        ] if contact_data.get("email_id") else [], 
        "phone_nos": [
            {
                "phone": contact_data.get("phone"),
                "is_primary_mobile_no": 1, 
            }
        ] if contact_data.get("phone") else [],  
    })
    contact.insert(ignore_permissions=True)
    frappe.msgprint(f"New Contact {contact.name} created successfully.")
    return contact.name
