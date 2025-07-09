import frappe
from frappe import _
from frappe.utils import format_date
from hrms.hr.doctype.attendance_request.attendance_request import AttendanceRequest

class CustomAttendanceRequest(AttendanceRequest):
    def validate(self):
        super().validate()
        if self.custom_time and self.shift:
            shift_doc = frappe.get_doc("Shift Type", self.shift)
            working_threshold = shift_doc.custom_working_hours_threshold_for_present_day or 0

            if self.custom_time > working_threshold:
                frappe.throw(
                    _("Entered time ({0} hrs) exceeds the allowed working hour threshold ({1} hrs) for shift '{2}'.").format(
                        self.custom_time, working_threshold, self.shift
                    ),
                    title=_("Invalid Working Time")
                )
        if self.reason == "Early Leave/Late Arrive":
            self.check_early_leave_limit()
            self.ensure_same_date_for_early_leave()

    def check_early_leave_limit(self):
        hr_settings = frappe.get_single("HR Settings")
        payroll_start = hr_settings.payroll_start_date
        payroll_end = hr_settings.payroll_end_date

        # Fetch existing approved Early Leave/Late Arrive requests for this employee in the current payroll period
        early_leave_requests = frappe.get_all(
            "Attendance Request",
            filters={
                "employee": self.employee,
                "reason": "Early Leave/Late Arrive",
                "from_date": ["between", [payroll_start, payroll_end]],
                "workflow_state": "Approved",
                "docstatus": 1,
                "name": ["!=", self.name]  # Exclude current document (in case of update)
            },
            fields=["name", "from_date", "to_date"]
        )
        if early_leave_requests:
            msg = _("Employee {0} already has an approved Early Leave/Late Arrive request between {1} and {2}. Only one allowed per payroll period.").format(
                frappe.bold(self.employee),
                format_date(payroll_start),
                format_date(payroll_end)
            )
            frappe.throw(msg, title=_("Duplicate Early Leave Request"))

    def ensure_same_date_for_early_leave(self):
        if self.from_date != self.to_date:
            frappe.throw(
                _("For Early Leave/Late Arrive, From Date and To Date must be the same."),
                title=_("Invalid Date Range")
            )