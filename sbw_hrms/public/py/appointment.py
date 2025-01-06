import frappe
from erpnext.crm.doctype.appointment.appointment import Appointment
from frappe.utils import getdate, nowdate, get_time
from frappe import _

class customAppointment(Appointment):
    def validate(self):
        # self.check_schedule_date()
        self.check_rfid_availability() 
        self.validate_appointment()
        self.check_employee_availability()
        self.check_slot_availability()
        self.merge_customer_and_employee()


    def after_insert(self):
        pass

    def validate_appointment(self):
        # Validate primary fields if custom_search_by_contact is not set
        if not self.custom_search_by_contact:
            if not (self.customer_name and self.customer_email and self.customer_phone_number):
                frappe.throw(_("Please provide Customer Name, Email, and Phone Number."))

            # Check if Contact exists based on email or phone
            contact = frappe.db.get_value(
                "Contact",
                {
                    "email_id": self.customer_email,
                    "mobile_no": self.customer_phone_number,
                },
                "name",
            )

            if contact:
                # Link existing contact
                frappe.msgprint(_("A Contact with the same details already exists."))
                # self.custom_search_by_contact = contact
            else:
                # Create new Contact
                create_new_contact({
                    "first_name": self.customer_name,
                    "last_name": self.custom_last_name,
                    "gender": self.custom_gender,
                    "email_id": self.customer_email,
                    "phone": self.customer_phone_number,
                }, self)

        # Validate attendees list
        if self.custom_attendees_list:
            for attendee in self.custom_attendees_list:
                if not attendee.search_by_contact:
                    # contact = frappe.db.get_value(
                    #     "Contact",
                    #     {
                    #         "email_ids.email_id": attendee.email,
                    #         "phone_nos.phone": attendee.phone,
                    #     },
                    #     "name",
                    # )

                    # if contact:
                    #     # Link existing contact
                    #     # attendee.search_by_contact = contact
                    # else:
                        # Create new Contact for attendee
                        new_contact = create_new_contact({
                            "first_name": attendee.first_name,
                            "last_name": attendee.last_name,
                            "gender": attendee.gender,
                            "email_id": attendee.email,
                            "mobile_no": attendee.phone_number,
                        }, self)

                        new_contact.save()
                        frappe.db.commit()

                        # if new_contact:
                        #     # attendee.search_by_contact = new_contact.name
                        # else:
                        #     frappe.throw(_("Failed to create a Contact for attendee: {0}").format(attendee.first_name))


      



    
    def merge_customer_and_employee(self):

        # print("custom_appointmentwith ",self.custom_appointmentwith)
        # Ensure that both customer_name and custom_appointmentwith are present
        if self.customer_name and self.custom_appointmentwith:
            # Fetch the full_name of the linked employee (custom_appointmentwith)
            full_name = frappe.db.get_value("Employee Appointment", self.custom_appointmentwith, "user_name")
        
            # Merge customer_name and employee full_name into custom_visitor_employee
            self.custom_visitor_employee = f"{self.customer_name} - {full_name}"

    def check_rfid_availability(self):
        # Check if custom_rfid_no is set
        if not self.custom_rfid_no:
            return

        existing_appointments = frappe.get_all(
            "Appointment",
            filters={
                "custom_rfid_no": self.custom_rfid_no,
                "name": ["!=", self.name],  # Exclude the current record
            },
            fields=["name", "custom_visitor_checkout"]
        )

        for appointment in existing_appointments:
            if not appointment.get("custom_visitor_checkout"):
                frappe.throw(
                    _("The RFID Card is already assigned to an Visitor").format(self.custom_rfid_no)
                )

    def check_schedule_date(self):
        if self.scheduled_time and self.custom_scheduled_to_time:
            # Convert both fields to dates for comparison
            scheduled_date = getdate(self.scheduled_time)
            custom_scheduled_date = getdate(self.custom_scheduled_to_time)

            if scheduled_date != custom_scheduled_date:
                frappe.throw(_("Scheduled From and To Time must be on the same date."))

        # Get today's date
        today_date = getdate(nowdate())

        if self.scheduled_time:
            scheduled_date = getdate(self.scheduled_time)

            if scheduled_date != today_date:
                # Set status to "Scheduled" if not today's date
                self.status = "Scheduled"
            else:
                # Set status to "Open" for today's appointments
                self.status = "Open"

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



def create_new_contact(details, self):
        """
        Helper function to create a new Contact and link it to the document.
        """
        try:
            contact = frappe.get_doc({
                "doctype": "Contact",
                "first_name": details.get("first_name"),
                "last_name": details.get("last_name", ""),
                "gender": details.get("gender", ""),
                "email_ids": [{
                    "email_id": details.get("email_id"),
                    "is_primary": 1,  # Set as the primary email
                }],
                "phone_nos": [{
                    "phone": details.get("phone"),
                    "is_primary_mobile_no": 1,  # Set as the primary phone number
                }],
            })

            contact.insert(ignore_permissions=True)
            frappe.msgprint(_("New Contact created successfully: {0}").format(contact.name))
            return contact
        except Exception as e:
            frappe.log_error(message=str(e), title="Contact Creation Error")
            frappe.throw(_("Failed to create a new Contact: {0}").format(str(e)))