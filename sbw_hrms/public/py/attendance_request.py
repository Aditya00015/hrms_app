import frappe
from frappe import _
from frappe.utils import format_date  ,getdate
from hrms.hr.doctype.attendance_request.attendance_request import AttendanceRequest


class CustomAttendanceRequest(AttendanceRequest):
    def validate(self):
        super().validate()
        self.check_request_limit()

        if self.reason in ["Early Leave", "Late Arrive"]:
            self.check_request_limit_for_reason(self.reason)
            self.ensure_same_date_for_reason()

    def check_request_limit(self):
        if self.from_date == self.to_date:
            if self.custom_duration and self.shift:
                shift_doc = frappe.get_doc("Shift Type", self.shift)
                working_threshold = (
                    shift_doc.custom_working_hours_threshold_for_present_day or 0
                )

                try:
                    duration_hours = float(str(self.custom_duration).split()[0])
                except (ValueError, IndexError):
                    frappe.throw(
                        _(
                            "Invalid custom duration format. Please enter a numeric value like '14 Hours'."
                        )
                    )

                if duration_hours > working_threshold:
                    self.custom_full_day = 1
                    frappe.msgprint(
                        _(
                            "Entered time ({0} hrs) exceeds the working hour threshold ({1} hrs) for shift '{2}'. Marked as Full Day."
                        ).format(duration_hours, working_threshold, self.shift),
                        title=_("Marked as Full Day"),
                        indicator="orange",
                    )

    def check_request_limit_for_reason(self, reason):
        hr_settings = frappe.get_single("HR Settings")
        payroll_start = hr_settings.payroll_start_date
        payroll_end = hr_settings.payroll_end_date

        existing_requests = frappe.get_all(
            "Attendance Request",
            filters={
                "employee": self.employee,
                "reason": reason,
                "from_date": ["between", [payroll_start, payroll_end]],
                "workflow_state": "Approved",
                "docstatus": 1,
                "name": ["!=", self.name],
            },
            fields=["name", "from_date", "to_date"],
        )

        if existing_requests:
            frappe.throw(
                _(
                    "Employee {0} already has an approved {1} request between {2} and {3}. Only one allowed per payroll period."
                ).format(
                    frappe.bold(self.employee),
                    reason,
                    format_date(payroll_start),
                    format_date(payroll_end),
                ),
                title=_("Duplicate {0} Request".format(reason)),
            )

    def ensure_same_date_for_reason(self):
        if self.from_date != self.to_date:
            frappe.throw(
                _("For this request type, From Date and To Date must be the same."),
                title=_("Invalid Date Range"),
            )

@frappe.whitelist()
def get_employee_shift(employee):
    today = getdate()
    from_date = today
    to_date = today

    shift_assignment = frappe.get_all(
        "Shift Assignment",
        filters={
            "employee": employee,
            "status": "Active",
            "start_date": ["<=", to_date],
            "end_date": [">=", from_date],
        },
        fields=["shift_type"],
        limit=1,
    )

    if shift_assignment:
        return shift_assignment[0].shift_type

    default_shift = frappe.db.get_value("Employee", employee, "default_shift")
    if default_shift:
        return default_shift

    return None
