import frappe
from hrms.hr.doctype.shift_type.shift_type import ShiftType
from datetime import datetime, timedelta
from itertools import groupby

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, cint, create_batch, get_datetime, get_time, getdate, time_diff

from erpnext.setup.doctype.employee.employee import get_holiday_list_for_employee
from erpnext.setup.doctype.holiday_list.holiday_list import is_holiday

from hrms.hr.doctype.attendance.attendance import mark_attendance
from hrms.hr.doctype.employee_checkin.employee_checkin import (
	calculate_working_hours,
	mark_attendance_and_link_log,
)
from hrms.hr.doctype.shift_assignment.shift_assignment import get_employee_shift, get_shift_details
from hrms.utils import get_date_range
from hrms.utils.holiday_list import get_holiday_dates_between



class CustomShiftType(ShiftType):

    def get_attendance(self, logs):
        late_entry = early_exit = False

        total_working_hours, in_time, out_time = calculate_working_hours(
            logs,
            self.determine_check_in_and_check_out,
            self.working_hours_calculation_based_on
        )

        late_entry_grace = timedelta(minutes=cint(self.late_entry_grace_period or 0))
        early_exit_grace = timedelta(minutes=cint(self.early_exit_grace_period or 0))

        required_hours = self.custom_working_hours_threshold_for_present_day or 0
        remaining_hours = required_hours - total_working_hours
        grace_hours = early_exit_grace.total_seconds() / 3600.0

        hr_settings = frappe.get_single("HR Settings")
        payroll_start = hr_settings.payroll_start_date
        payroll_end = hr_settings.payroll_end_date

        # ----------------- LATE ENTRY ----------------- #
        previous_late_entries = frappe.db.get_all(
            "Attendance",
            filters={
                "employee": logs[0].employee,
                "status":"Present",
                "early_exit": 1,
                "working_hours": ["<", self.custom_working_hours_threshold_for_present_day],
                "attendance_date": ["between", [payroll_start, payroll_end]],
                "docstatus": 1
            }
        ) or []	

        if cint(self.enable_late_entry_marking) and in_time:
            if in_time > logs[0].shift_start + late_entry_grace:
                late_entry = True

        # ----------------- EARLY EXIT ----------------- #
        # early_exits = []
        if cint(self.enable_early_exit_marking) and out_time:
            if out_time < (logs[0].shift_end - early_exit_grace):
                early_exit = True
            elif out_time >= (logs[0].shift_end - early_exit_grace) and remaining_hours <= grace_hours and remaining_hours > 0:
                early_exit = True
        print("previous_late_entries \n\n\n\n\n\n\n\n\n\n", previous_late_entries , len(previous_late_entries)) 

        # ----------------- LATE ENTRY CASE ----------------- #
        if len(previous_late_entries) < 3:
            if total_working_hours >= required_hours or total_working_hours < required_hours:
                return "Present", total_working_hours, late_entry, early_exit, in_time, out_time
            elif self.working_hours_threshold_for_half_day and total_working_hours >= self.working_hours_threshold_for_half_day:
                return "Half Day", total_working_hours, late_entry, early_exit, in_time, out_time
            else:
                return "Absent", total_working_hours, late_entry, early_exit, in_time, out_time
            

        # ----------------- FINAL STATUS ----------------- #
        if total_working_hours >= required_hours:
            return "Present", total_working_hours, late_entry, early_exit, in_time, out_time
        elif self.working_hours_threshold_for_half_day and total_working_hours >= self.working_hours_threshold_for_half_day:
            return "Half Day", total_working_hours, late_entry, early_exit, in_time, out_time
        else:
            return "Absent", total_working_hours, late_entry, early_exit, in_time, out_time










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



def update_last_sync_of_checkin():
    # Get today's date
    today = getdate()

    end_of_today = datetime.combine(today, datetime.max.time()).replace(microsecond=0)

    shift_types = frappe.db.get_all("Shift Type", pluck="name", filters={"enable_auto_attendance": 1})

    for name in shift_types:
        frappe.db.set_value("Shift Type", name, "last_sync_of_checkin", end_of_today)

    frappe.db.commit()
    frappe.logger().info(f"Shift Type sync updated to {end_of_today}")

