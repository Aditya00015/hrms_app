# Copyright (c) 2024, sanskar technolab and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import today, getdate, add_days, add_months, add_to_date
from datetime import datetime, timedelta


class Acknowledgement(Document):
	pass


def update_repeat_acknowledgement():
    today_date = getdate(today())

    acknowledgements = frappe.db.get_list(
        'Acknowledgement',
        filters={'acknowledgement_status': 'Active'},
        fields=['*']
    )

    for ack in acknowledgements:
        ack_doc = frappe.get_doc("Acknowledgement", ack.name)
        date = getdate(ack_doc.date)
        new_date = None

        # --- REPEAT LOGIC ---
        if ack_doc.repeat_type == "Does not repeat":
            continue

        elif ack_doc.repeat_type == "Daily":
            new_date = today_date

        elif ack_doc.repeat_type == "Weekly":
            if not ack_doc.day:
                continue
            if today_date.weekday() == get_weekday_number(ack_doc.day) and today_date > date:
                new_date = today_date
            else:
                continue

        elif ack_doc.repeat_type == "Monthly":
            if today_date.day == date.day and today_date > date:
                new_date = today_date
            else:
                continue

        elif ack_doc.repeat_type == "Custom":
            repeat_every = ack_doc.repeat_every or 1
            if ack_doc.custom_recurrence == "Day":
                days_passed = (today_date - ack_doc.date).days
                if days_passed % repeat_every == 0:
                    new_date = today_date
                else:
                    continue

            elif ack_doc.custom_recurrence == "Week":
                if not ack_doc.day:
                    continue
                weeks_passed = (today_date - ack_doc.date).days // 7
                if today_date.weekday() == get_weekday_number(ack_doc.day) and weeks_passed % repeat_every == 0:
                    new_date = today_date
                else:
                    continue

            elif ack_doc.custom_recurrence == "Month":
                if today_date.day == ack_doc.date.day:
                    months_passed = (today_date.year - ack_doc.date.year) * 12 + (today_date.month - ack_doc.date.month)
                    if months_passed % repeat_every == 0:
                        new_date = today_date
                    else:
                        continue
                else:
                    continue

        else:
            continue

        # --- CREATE LOG FOR ACTIVE EMPLOYEES ---
        employees = frappe.db.get_all("Employee", filters={"status": "Active"}, fields=["user_id", "employee_name"])
        for emp in employees:
            context = get_context_data(ack_doc.for_doctype, emp.user_id)
            rendered_text = frappe.render_template(ack_doc.acknowledgement_text or "", context)

            log = frappe.get_doc({
                "doctype": "Acknowledgement Log",
                "acknowledgement": ack_doc.name,
                "for_user": emp.user_id,
                "subject": ack_doc.acknowledgement_title,
                "message": rendered_text,
                "read": 0
            })
            log.insert(ignore_permissions=True)

        # --- UPDATE DATE ---
        ack_doc.date = new_date
        ack_doc.save()

    frappe.db.commit()
    print("Acknowledgement Logs and Dates updated successfully.")

    

def get_weekday_number(day_name):
    days = {
        "Monday": 0,
        "Tuesday": 1,
        "Wednesday": 2,
        "Thursday": 3,
        "Friday": 4,
        "Saturday": 5,
        "Sunday": 6
    }
    return days.get(day_name, -1)



def get_context_data(doctype, user_id):
    context = {}

    # Get Employee from user_id
    employee_list = frappe.db.get_list(
        "Employee",
        filters={"user_id": user_id},
        fields=["name"]
    )
    if not employee_list:
        return context

    employee = employee_list[0]["name"]

    # --- Attendance Special Logic ---
    if doctype == "Attendance":
        today_date = datetime.now().date()
        check_date = today_date - timedelta(days=1)

        # Check if yesterday is a holiday
        is_holiday = frappe.db.exists("Holiday", {"holiday_date": check_date})

        # Get yesterday's attendance
        attendance = frappe.db.get_list(
            "Attendance",
            filters={"employee": employee, "attendance_date": check_date},
            fields="*",
            limit=1
        )

        # If it's a holiday and employee is present, use it
        if is_holiday and attendance and attendance[0].get("status") == "Present":
            final_attendance = attendance[0]
            final_date = check_date

        else:
            # Find last working day attendance (skip holidays)
            while frappe.db.exists("Holiday", {"holiday_date": check_date}):
                check_date -= timedelta(days=1)

            working_day_attendance = frappe.db.get_list(
                "Attendance",
                filters={"employee": employee, "attendance_date": check_date},
                fields="*",
                limit=1
            )

            if not working_day_attendance:
                return context  # no attendance found

            final_attendance = working_day_attendance[0]
            final_date = check_date

        # Set fields to context
        context.update(final_attendance)
        context["yesterday"] = final_date.strftime('%d-%m-%Y')
        context["attendance_date"] = final_date

    # --- Generic Logic for Other Doctypes ---
    else:
        records = frappe.db.get_list(
            doctype,
            filters={"employee": employee},
            fields="*",
            order_by="modified desc",
            limit=1
        )

        if records:
            context.update(records[0])
            context["yesterday"] = (getdate(today()) - timedelta(days=1)).strftime('%d-%m-%Y')

    return context


def create_upcoming_holiday_acknowledgements():
    today_date = getdate(today())

    acknowledgements = frappe.get_all("Acknowledgement", filters={
        "acknowledgement_status": "Active"
    }, fields=["name", "acknowledgement_title", "holiday_list", "assign_before_days", "acknowledgement_text", "for_doctype"])

    for ack in acknowledgements:
        if not ack.holiday_list or not ack.assign_before_days:
            continue

        holiday_dates = frappe.get_all("Holiday", filters={
            "parent": ack.holiday_list,
            "parenttype": "Holiday List"
        }, fields=["holiday_date", "description"])

        for holiday in holiday_dates:
            holiday_date = getdate(holiday.holiday_date)

            # Skip past holidays
            if holiday_date <= today_date:
                continue

            # Skip Sundays
            if holiday_date.weekday() == 6:  # 6 = Sunday
                continue

            # If today is (holiday - assign_before_days), create log
            if holiday_date - timedelta(days=ack.assign_before_days) == today_date:
                # Get all active employees
                employees = frappe.get_all("Employee", filters={"status": "Active"}, fields=["user_id", "employee_name"])
                ack_doc = frappe.get_doc("Acknowledgement", ack.name)

                for emp in employees:
                    context = get_context_data(ack_doc.for_doctype, emp.user_id)
                    context["upcoming_holiday"] = holiday_date.strftime('%d-%m-%Y')
                    context["holiday_description"] = holiday.description

                    rendered_text = frappe.render_template(ack_doc.acknowledgement_text or "", context)

                    log = frappe.get_doc({
                        "doctype": "Acknowledgement Log",
                        "acknowledgement": ack_doc.name,
                        "for_user": emp.user_id,
                        "subject": ack_doc.acknowledgement_title,
                        "message": rendered_text,
                        "read": 0
                    })
                    log.insert(ignore_permissions=True)

    frappe.db.commit()
    print("Upcoming Holiday Acknowledgement Logs created.")
