import frappe
from hrms.hr.doctype.shift_type.shift_type import ShiftType
from datetime import datetime, timedelta
from itertools import groupby

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import (
    add_days,
    cint,
    create_batch,
    get_datetime,
    get_time,
    getdate,
    time_diff,
)

from erpnext.setup.doctype.employee.employee import get_holiday_list_for_employee
from erpnext.setup.doctype.holiday_list.holiday_list import is_holiday

from hrms.hr.doctype.attendance.attendance import mark_attendance
from hrms.hr.doctype.employee_checkin.employee_checkin import (
    calculate_working_hours,
    mark_attendance_and_link_log,
)
from hrms.hr.doctype.shift_assignment.shift_assignment import (
    get_employee_shift,
    get_shift_details,
)
from hrms.utils import get_date_range
from hrms.utils.holiday_list import get_holiday_dates_between

EMPLOYEE_CHUNK_SIZE = 50


class CustomShiftType(ShiftType):

    def get_attendance(self, logs):
        """Return attendance_status, working_hours, late_entry, early_exit, in_time, out_time
        for a set of logs belonging to a single shift.
        Assumptions:
        1. These logs belongs to a single shift, single employee and it's not in a holiday date.
        2. Logs are in chronological order
        """
        late_entry = early_exit = False
        total_working_hours, in_time, out_time = calculate_working_hours(
            logs, self.determine_check_in_and_check_out, self.working_hours_calculation_based_on
        )

        # ----------------- LATE ENTRY ----------------- #
        if (
            cint(self.enable_late_entry_marking)
            and in_time
            and in_time > logs[0].shift_start + timedelta(minutes=cint(self.late_entry_grace_period))
        ):
            late_entry = True

        # ----------------- EARLY EXIT ----------------- #
        if (
            cint(self.enable_early_exit_marking)
            and out_time
            and out_time < logs[0].shift_end - timedelta(minutes=cint(self.early_exit_grace_period))
        ):
            early_exit = True

        # ----------------- EXTRA LOGIC: Previous Late Entries ----------------- #
        hr_settings = frappe.get_single("HR Settings")
        payroll_start = hr_settings.payroll_start_date
        payroll_end = hr_settings.payroll_end_date

        previous_late_entries = (
            frappe.db.get_all(
                "Attendance",
                filters={
                    "employee": logs[0].employee,
                    "status": "Present",
                    "working_hours": [
                        "<",
                        self.custom_working_hours_threshold_for_present_day,
                    ],
                    "attendance_date": ["between", [payroll_start, payroll_end]],
                    "docstatus": 1,
                },
                order_by="attendance_date asc",
            )
            or []
        )

        # If fewer than 3 late occurrences in payroll cycle → always Present
        if len(previous_late_entries) < 3 and self.working_hours_threshold_for_half_day:
            if total_working_hours >= self.working_hours_threshold_for_half_day:
                return "Present", total_working_hours, late_entry, early_exit, in_time, out_time

        # ----------------- DEFAULT FRAPPE LOGIC ----------------- #
        if (
            self.working_hours_threshold_for_absent
            and total_working_hours < self.working_hours_threshold_for_absent
        ):
            return "Absent", total_working_hours, late_entry, early_exit, in_time, out_time

        if (
            self.working_hours_threshold_for_half_day
            and total_working_hours < self.working_hours_threshold_for_half_day
        ):
            return "Half Day", total_working_hours, late_entry, early_exit, in_time, out_time

        return "Present", total_working_hours, late_entry, early_exit, in_time, out_time


    # def get_attendance(self, logs):
    #     late_entry = early_exit = False

    #     total_working_hours, in_time, out_time = calculate_working_hours(
    #         logs,
    #         self.determine_check_in_and_check_out,
    #         self.working_hours_calculation_based_on,
    #     )

    #     late_entry_grace = timedelta(minutes=cint(self.late_entry_grace_period or 0))
    #     early_exit_grace = timedelta(minutes=cint(self.early_exit_grace_period or 0))

    #     required_hours = self.custom_working_hours_threshold_for_present_day or 0
    #     remaining_hours = required_hours - total_working_hours
    #     grace_hours = early_exit_grace.total_seconds() / 3600.0

    #     hr_settings = frappe.get_single("HR Settings")
    #     payroll_start = hr_settings.payroll_start_date
    #     payroll_end = hr_settings.payroll_end_date

    #     # ----------------- LATE ENTRY ----------------- #
    #     previous_late_entries = (
    #         frappe.db.get_all(
    #             "Attendance",
    #             filters={
    #                 "employee": logs[0].employee,
    #                 "status": "Present",
    #                 # "early_exit": 1,
    #                 "working_hours": [
    #                     "<",
    #                     self.custom_working_hours_threshold_for_present_day,
    #                 ],
    #                 "attendance_date": ["between", [payroll_start, payroll_end]],
    #                 "docstatus": 1,
    #             },
    #             order_by="attendance_date asc",
    #         )
    #         or []
    #     )

    #     if cint(self.enable_late_entry_marking) and in_time:
    #         if in_time > logs[0].shift_start + late_entry_grace:
    #             late_entry = True

    #     # ----------------- EARLY EXIT ----------------- #
    #     # early_exits = []
    #     if cint(self.enable_early_exit_marking) and out_time:
    #         if out_time < (logs[0].shift_end - early_exit_grace):
    #             early_exit = True
    #         elif (
    #             out_time >= (logs[0].shift_end - early_exit_grace)
    #             and remaining_hours <= grace_hours
    #             and remaining_hours > 0
    #         ):
    #             early_exit = True


    #     # ----------------- LATE ENTRY CASE ----------------- #
    #     if len(previous_late_entries) < 3 and self.working_hours_threshold_for_half_day and total_working_hours >= self.working_hours_threshold_for_half_day:
    #      # For first 3 occurrences → always Present
    #         return (
    #             "Present",
    #             total_working_hours,
    #             late_entry,
    #             early_exit,
    #             in_time,
    #             out_time,
    #         )
    #     else:
    #         # After 3 → apply normal rules
    #         if total_working_hours >= required_hours:
    #             return (
    #                 "Present",
    #                 total_working_hours,
    #                 late_entry,
    #                 early_exit,
    #                 in_time,
    #                 out_time,
    #             )
    #         elif (
    #             self.working_hours_threshold_for_half_day
    #             and total_working_hours >= self.working_hours_threshold_for_half_day
    #         ):
    #             return (
    #                 "Half Day",
    #                 total_working_hours,
    #                 late_entry,
    #                 early_exit,
    #                 in_time,
    #                 out_time,
    #             )
    #         else:
    #             return (
    #                 "Absent",
    #                 total_working_hours,
    #                 late_entry,
    #                 early_exit,
    #                 in_time,
    #                 out_time,
    #             )

        # ----------------- FINAL STATUS ----------------- #
        # if total_working_hours >= required_hours:
        #     return (
        #         "Present",
        #         total_working_hours,
        #         late_entry,
        #         early_exit,
        #         in_time,
        #         out_time,
        #     )
        # elif (
        #     self.working_hours_threshold_for_half_day
        #     and total_working_hours >= self.working_hours_threshold_for_half_day
        # ):
        #     return (
        #         "Half Day",
        #         total_working_hours,
        #         late_entry,
        #         early_exit,
        #         in_time,
        #         out_time,
        #     )
        # else:
        #     return (
        #         "Absent",
        #         total_working_hours,
        #         late_entry,
        #         early_exit,
        #         in_time,
        #         out_time,
        #     )

    @frappe.whitelist()
    def process_auto_attendance(self):
        if (
            not cint(self.enable_auto_attendance)
            or not self.process_attendance_after
            or not self.last_sync_of_checkin
        ):
            return

        logs = self.get_employee_checkins()
        group_key = lambda x: (x["employee"], x["shift_start"])  # noqa
        valid_logs = [log for log in logs if log.get("shift_start")]
        for key, group in groupby(sorted(valid_logs, key=group_key), key=group_key):
            single_shift_logs = list(group)
            attendance_date = key[1].date()
            employee = key[0]

            if not self.should_mark_attendance(employee, attendance_date):
                continue
            (
                attendance_status,
                working_hours,
                late_entry,
                early_exit,
                in_time,
                out_time,
            ) = self.get_attendance(single_shift_logs)

            mark_attendance_and_link_log(
                single_shift_logs,
                attendance_status,
                attendance_date,
                working_hours,
                late_entry,
                early_exit,
                in_time,
                out_time,
                self.name,
            )

        # commit after processing checkin logs to avoid losing progress
        frappe.db.commit()  # nosemgrep

        assigned_employees = self.get_assigned_employees(
            self.process_attendance_after, True
        )
        # mark absent in batches & commit to avoid losing progress since this tries to process remaining attendance
        # right from "Process Attendance After" to "Last Sync of Checkin"
        for batch in create_batch(assigned_employees, EMPLOYEE_CHUNK_SIZE):
            for employee in batch:
                self.mark_absent_for_dates_with_no_attendance(employee)
                self.mark_absent_for_half_day_dates(employee)

            frappe.db.commit()  # nosemgrep


import frappe
from frappe.utils import getdate, nowdate
from dateutil.relativedelta import relativedelta


def update_payroll_dates():
    hr_settings = frappe.get_single("HR Settings")

    if not hr_settings.payroll_start_date or not hr_settings.payroll_end_date:
        return

    today = getdate(nowdate())
    old_start = getdate(hr_settings.payroll_start_date)
    old_end = getdate(hr_settings.payroll_end_date)

    # Update only if today is after the old payroll end date
    if today > old_end:
        # Shift both dates to next month (same day)
        new_start = old_start + relativedelta(months=1)
        new_end = old_end + relativedelta(months=1)

        hr_settings.payroll_start_date = new_start
        hr_settings.payroll_end_date = new_end
        hr_settings.save()
        frappe.db.commit()
