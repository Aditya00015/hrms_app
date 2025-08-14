import frappe
from frappe import _
from frappe.utils import format_date
from hrms.hr.doctype.attendance_request.attendance_request import AttendanceRequest

class CustomAttendanceRequest(AttendanceRequest):
    def validate(self):
        super().validate()
        # if self.custom_time and self.shift:
        #     shift_doc = frappe.get_doc("Shift Type", self.shift)
        #     working_threshold = shift_doc.custom_working_hours_threshold_for_present_day or 0

        #     if self.custom_time > working_threshold:
        #         frappe.throw(
        #             _("Entered time ({0} hrs) exceeds the allowed working hour threshold ({1} hrs) for shift '{2}'.").format(
        #                 self.custom_time, working_threshold, self.shift
        #             ),
        #             title=_("Invalid Working Time")
        #         )

        # Check limits separately for Early Leave and Late Arrive
        if self.reason in ["Early Leave", "Late Arrive"]:
            self.check_request_limit_for_reason(self.reason)
            self.ensure_same_date_for_reason()

    def check_request_limit_for_reason(self, reason):
        hr_settings = frappe.get_single("HR Settings")
        payroll_start = hr_settings.payroll_start_date
        payroll_end = hr_settings.payroll_end_date

        # Fetch existing approved requests of the same type for this payroll period
        existing_requests = frappe.get_all(
            "Attendance Request",
            filters={
                "employee": self.employee,
                "reason": reason,
                "from_date": ["between", [payroll_start, payroll_end]],
                "workflow_state": "Approved",
                "docstatus": 1,
                "name": ["!=", self.name]  
            },
            fields=["name", "from_date", "to_date"]
        )

        if existing_requests:
            frappe.throw(
                _("Employee {0} already has an approved {1} request between {2} and {3}. Only one allowed per payroll period.").format(
                    frappe.bold(self.employee),
                    reason,
                    format_date(payroll_start),
                    format_date(payroll_end)
                ),
                title=_("Duplicate {0} Request".format(reason))
            )

    def ensure_same_date_for_reason(self):
        if self.from_date != self.to_date:
            frappe.throw(
                _("For this request type, From Date and To Date must be the same."),
                title=_("Invalid Date Range")
            )
