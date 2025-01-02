import frappe
from erpnext.crm.doctype.appointment.appointment import Appointment
from frappe.utils import getdate, nowdate, get_time
from frappe import _

class customAppointment(Appointment):
    def validate(self):
        self.check_schedule_date()
        self.check_employee_availability()
        self.check_slot_availability()


    def after_insert(self):
        pass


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
            employee = frappe.get_doc("Employee", self.custom_appointmentwith)

            if not (employee.custom_from_time and employee.custom_to_time):
                frappe.throw(_("The employee's availability times are not set."))

            # Convert employee availability to time objects
            employee_from_time = get_time(employee.custom_from_time)
            employee_to_time = get_time(employee.custom_to_time)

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
