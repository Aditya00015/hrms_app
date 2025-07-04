# Copyright (c) 2025, sanskar technolab and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import getdate

def execute(filters=None):
    filters = filters or {}
    date = getdate(filters.get("date"))
    employee_id = filters.get("employee")

    employee_filters = {"status": "Active"}
    if employee_id:
        employee_filters["name"] = employee_id

    all_employees = frappe.get_all("Employee", filters=employee_filters, fields=["name", "employee_name"])

    checkin_map = {}

    checkins = frappe.get_all(
        "Employee Checkin",
        filters={"time": ["between", [f"{date} 00:00:00", f"{date} 23:59:59"]]},
        fields=["employee", "log_type"]
    )

    for chk in checkins:
        if chk.employee not in checkin_map:
            checkin_map[chk.employee] = {'IN': False, 'OUT': False}
        if chk.log_type == "IN":
            checkin_map[chk.employee]['IN'] = True
        elif chk.log_type == "OUT":
            checkin_map[chk.employee]['OUT'] = True

    result = []
    for emp in all_employees:
        emp_checkin = checkin_map.get(emp.name, {"IN": False, "OUT": False})
        if not emp_checkin["IN"] or not emp_checkin["OUT"]:
            result.append({
                "name": emp.name,
                "employee_name": emp.employee_name,
                "checked_in": ('<span style="color:green;">Yes</span>' if emp_checkin["IN"]
                                else '<span style="color:red;">No</span>'),
                "checked_out": ('<span style="color:green;">Yes</span>' if emp_checkin["OUT"]
                                else '<span style="color:red;">No</span>'),

            })

    columns = [
        {"label": "Employee ID", "fieldname": "name", "fieldtype": "Link", "options": "Employee", "width": 120},
        {"label": "Employee Name", "fieldname": "employee_name", "fieldtype": "Data", "width": 200},
        {"label": "Checked In", "fieldname": "checked_in", "fieldtype": "Data", "width": 100},
        {"label": "Checked Out", "fieldname": "checked_out", "fieldtype": "Data", "width": 100}
    ]

    return columns, result
