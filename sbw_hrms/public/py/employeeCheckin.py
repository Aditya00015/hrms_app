import frappe
from frappe import _
import ast
from hrms.hr.doctype.employee_checkin.employee_checkin import EmployeeCheckin
from datetime import datetime, timedelta

from frappe.utils import nowdate, add_days
from frappe.desk.doctype.notification_log.notification_log import (
    enqueue_create_notification,
)


class CustomEmployeeCheckin(EmployeeCheckin):
    def after_insert(self):
        if self.log_type == "IN":
            self.after_checkin_notify()

    def after_checkin_notify(self):
        if not self.employee:
            return

        today = datetime.now().date()
        check_date = today - timedelta(days=1)

        # Step 1: First check if yesterday is a holiday
        is_holiday = frappe.db.exists("Holiday", {"holiday_date": check_date})

        attendance = frappe.db.get_value(
            "Attendance",
            {"employee": self.employee, "attendance_date": check_date},
            ["status", "in_time", "out_time", "name", "working_hours"],
            as_dict=True,
        )

        # Step 2: If it's a holiday and employee is present, use that date
        if is_holiday and attendance and attendance.status == "Present":
            final_date = check_date

        # Step 3: Else find the last working day with attendance
        else:
            while frappe.db.exists("Holiday", {"holiday_date": check_date}):
                check_date -= timedelta(days=1)

            final_date = check_date

            attendance = frappe.db.get_value(
                "Attendance",
                {"employee": self.employee, "attendance_date": final_date},
                ["status", "in_time", "out_time", "name", "working_hours"],
                as_dict=True,
            )

            if not attendance:
                return

        user_id = frappe.db.get_value("Employee", self.employee, "user_id")

        # Prevent duplicate notification
        already_notified = frappe.db.exists(
            "Notification Log",
            {
                "for_user": user_id,
                "document_type": "Attendance",
                "type": "Alert",
                "subject": f"Attendance History - {final_date.strftime('%d-%m-%Y')}",
            },
        )
        if already_notified:
            return

        # Context for template rendering
        context = {
            "yesterday": final_date.strftime("%d-%m-%Y"),
            "status": attendance.status,
            "in_time": attendance.in_time,
            "out_time": attendance.out_time,
            "working_hours": attendance.working_hours,
        }

        # Fetch acknowledgement template
        ack = frappe.db.get_all(
            "Acknowledgement",
            filters={"acknowledgement_title": ["like", "%Attendance%"]},
            fields=["name", "acknowledgement_text"],
            order_by="creation desc",
            limit=1,
        )

        if not ack:
            return

        ack_doc = frappe.get_doc("Acknowledgement", ack[0].name)
        template = ack_doc.acknowledgement_text
        if not template:
            return

        # Render the final message
        message = frappe.render_template(template, context)

        # Create Notification Log
        notification_log = frappe.get_doc({
            "doctype": "Notification Log",
            "subject": f"Attendance History - {final_date.strftime('%d-%m-%Y')}",
            "email_content": message,
            "for_user": user_id,
            "type": "Alert",
            "document_type": "Attendance",
            "document_name": attendance.name,
            "custom_send_mobile_noti": 1,
            "custom_acknowledgement": ack_doc.name,
        })
        notification_log.insert(ignore_permissions=True)


        # # Step 8: Attach Acknowledgement files to Notification Log
        # files = frappe.db.get_all(
        #     "File",
        #     filters={
        #         "attached_to_doctype": "Acknowledgement",
        #         "attached_to_name": ack_doc.name,
        #     },
        #     fields=["file_url"],
        # )

        # for file in files:
        #     frappe.get_doc(
        #         {
        #             "doctype": "File",
        #             "file_url": file.file_url,
        #             "attached_to_doctype": "Notification Log",
        #             "attached_to_name": notification_log.name,
        #         }
        #     ).insert(ignore_permissions=True)

    def validate(self):
        super().validate()
        employee = frappe.get_doc("Employee", self.employee)

        print("fetch_shift_employee \n\n\n\n\n\n\n\n\n\n\n",)
        if employee.designation:
            designation = frappe.get_doc("Designation", employee.designation)
            if not designation.custom_location_binding:
                # Skip branch-based location validation
                return

        employee_branch = employee.branch
        predefined_coordinates_str = frappe.db.get_value(
            "Branch", employee_branch, "custom_latitudes_and_longitudes"
        )
        predefined_coordinates = (
            ast.literal_eval(predefined_coordinates_str)
            if predefined_coordinates_str
            else []
        )
        employee_checkin_settings = frappe.get_doc("Employee Checkin Settings")
        tolerance = employee_checkin_settings.geolocation_tolerance
        branch_lat_lng_error = (
            employee_checkin_settings.none_branch_latitude_and_longtitude
        )
        checkin_lat_lng_error = (
            employee_checkin_settings.check_in_error_outside_branch_location
        )
        checkout_lat_lng_error = (
            employee_checkin_settings.check_out_error_outside_branch_location
        )
        match_found = False
        for lat, lng in predefined_coordinates:
            if lat is None or lng is None:
                frappe.msgprint(_(f"{branch_lat_lng_error}"))
                continue
            if (
                abs(self.latitude - lat) < tolerance
                and abs(self.longitude - lng) < tolerance
            ):
                match_found = True
                break
        if not match_found:
            if self.log_type == "IN":
                frappe.throw(_(f"{checkin_lat_lng_error}"))
            elif self.log_type == "OUT":
                frappe.throw(_(f"{checkout_lat_lng_error}"))
            else:
                frappe.msgprint(
                    _("Checkin Error: You are not within the Branch location.")
                )
        
