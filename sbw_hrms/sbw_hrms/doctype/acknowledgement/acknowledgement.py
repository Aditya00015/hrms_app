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
    # today_date = getdate("2025-07-02")  # Use current date for the update
    holiday_lists = frappe.db.get_all(
        "Acknowledgement",
        filters={"acknowledgement_status": "Active", "holiday_list": ["is", "set"]},
        distinct=True,
        pluck="holiday_list",
    )

    for hlist in holiday_lists:
        if frappe.db.exists("Holiday", {"holiday_date": today_date, "parent": hlist}):
            print(
                f"Today ({today_date}) is a holiday in list {hlist}. Skipping update."
            )
            return  # exit function entirely

    # --- Proceed if not a holiday ---
    acknowledgements = frappe.db.get_list(
        "Acknowledgement", filters={"acknowledgement_status": "Active"}, fields=["name"]
    )

    for ack in acknowledgements:
        ack_doc = frappe.get_doc("Acknowledgement", ack.name)
        ack_date = getdate(ack_doc.date)
        new_date = None

        # --- Handle Non-Repeating Acknowledgements ---
        if ack_doc.repeat_type == "Does not repeat":
            if today_date == ack_date:
                new_date = today_date

        # --- Handle Repeating Acknowledgements ---
        elif today_date >= ack_date:
            new_date = get_repeat_date(ack_doc, today_date, ack_date)
            
        # --- Adjust Date Based on Holiday (if applicable) ---
        if ack_doc.holiday_list and ack_doc.assign_before_days:
            adjusted_date = adjust_for_holiday(today_date, ack_doc)
            if adjusted_date:
                new_date = adjusted_date
        # --- Create Acknowledgement Logs for Employees ---

        if new_date:
            create_acknowledgement_logs(ack_doc)

            if ack_doc.for_doctype != "Holiday List" and ack_doc.repeat_type != "Does not repeat":
                ack_doc.date = new_date
                ack_doc.save()

    frappe.db.commit()
    print("Acknowledgement Logs and Dates updated successfully.")


def get_repeat_date(ack_doc, today_date, ack_date):
    """Determine the next repeat date based on the repeat type."""
    repeat_type = ack_doc.repeat_type
    day_name = ack_doc.day

    if repeat_type == "Daily":
        return today_date

    elif repeat_type == "Weekly":
        if day_name and today_date.weekday() == get_weekday_number(day_name):
            return today_date

    elif repeat_type == "Monthly":
        if today_date.day == ack_date.day:
            return today_date

    elif repeat_type == "Custom":
        repeat_every = ack_doc.repeat_every or 1
        days_passed = (today_date - ack_date).days

        if ack_doc.custom_recurrence == "Day" and days_passed % repeat_every == 0:
            return today_date

        elif ack_doc.custom_recurrence == "Week":
            if day_name and today_date.weekday() == get_weekday_number(day_name):
                weeks_passed = days_passed // 7
                if weeks_passed % repeat_every == 0:
                    return today_date

        elif ack_doc.custom_recurrence == "Month":
            if today_date.day == ack_date.day:
                months_passed = (today_date.year - ack_date.year) * 12 + (
                    today_date.month - ack_date.month
                )
                if months_passed % repeat_every == 0:
                    return today_date

    return None


def adjust_for_holiday(today_date, ack_doc):
    """Adjust the acknowledgement date if target date falls on a holiday."""
    target_date = add_days(today_date, ack_doc.assign_before_days)

    holiday = frappe.db.get_value(
        "Holiday",
        {"holiday_date": target_date, "parent": ack_doc.holiday_list},
        ["holiday_date"],
        as_dict=True,
    )

    if holiday:
        return target_date - timedelta(days=ack_doc.assign_before_days)

    return None


def create_acknowledgement_logs(ack_doc):
    """Generate logs for each active employee for the acknowledgement."""
    employees = frappe.db.get_all(
        "Employee", filters={"status": "Active"}, fields=["user_id"]
    )

    for emp in employees:
        if not emp.user_id:
            continue

        context = get_context_data(ack_doc.for_doctype, emp.user_id, ack_doc)
        try:
            rendered_text = frappe.render_template(
                ack_doc.acknowledgement_text or "", context
            )
        except Exception as e:
            frappe.log_error(
                f"Render error in Acknowledgement {ack_doc.name} for {emp.user_id}: {str(e)}"
            )
            continue

        frappe.get_doc(
            {
                "doctype": "Acknowledgement Log",
                "acknowledgement": ack_doc.name,
                "for_user": emp.user_id,
                "subject": ack_doc.acknowledgement_title,
                "message": rendered_text,
                "read": 0,
            }
        ).insert(ignore_permissions=True)


def get_weekday_number(day_name):
    """Return weekday number from day name."""
    days = {
        "Monday": 0,
        "Tuesday": 1,
        "Wednesday": 2,
        "Thursday": 3,
        "Friday": 4,
        "Saturday": 5,
        "Sunday": 6,
    }
    return days.get(day_name, -1)


def get_context_data(doctype, user_id, ack_doc=None):
    context = {}

    # Get Employee from user_id
    employee_list = frappe.db.get_list(
        "Employee", filters={"user_id": user_id}, fields=["name"]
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
            limit=1,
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
                limit=1,
            )

            if not working_day_attendance:
                return context  # no attendance found

            final_attendance = working_day_attendance[0]
            final_date = check_date

        # Set fields to context
        context.update(final_attendance)
        context["yesterday"] = final_date.strftime("%d-%m-%Y")
        context["attendance_date"] = final_date

    # --- Generic Logic for Other Doctypes ---
    elif (
        doctype == "Holiday List"
        and ack_doc
        and ack_doc.holiday_list
        and ack_doc.assign_before_days
    ):
        target_date = add_days(getdate(today()), ack_doc.assign_before_days)
        holiday = frappe.db.get_value(
            "Holiday",
            {"holiday_date": target_date, "parent": ack_doc.holiday_list},
            ["holiday_date", "description"],
            as_dict=True,
        )
        if holiday:
            context["holiday_date"] = holiday.holiday_date
            context["description"] = holiday.description

    else:
        records = frappe.db.get_list(
            doctype, fields="*", order_by="modified desc", limit=1
        )

        if records:
            context.update(records[0])
            # context["yesterday"] = (getdate(today()) - timedelta(days=1)).strftime(
            #     "%d-%m-%Y"
            # )

    return context


def create_upcoming_holiday_acknowledgements():
    today_date = getdate(today())

    acknowledgements = frappe.get_all(
        "Acknowledgement",
        filters={"acknowledgement_status": "Active"},
        fields=[
            "name",
            "acknowledgement_title",
            "holiday_list",
            "assign_before_days",
            "acknowledgement_text",
            "for_doctype",
        ],
    )

    for ack in acknowledgements:
        if not ack.holiday_list or not ack.assign_before_days:
            continue

        holiday_dates = frappe.get_all(
            "Holiday",
            filters={"parent": ack.holiday_list, "parenttype": "Holiday List"},
            fields=["holiday_date", "description"],
        )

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
                employees = frappe.get_all(
                    "Employee",
                    filters={"status": "Active"},
                    fields=["user_id", "employee_name"],
                )
                ack_doc = frappe.get_doc("Acknowledgement", ack.name)

                for emp in employees:
                    context = get_context_data(ack_doc.for_doctype, emp.user_id, ack_doc)
                    context["holiday_date"] = holiday_date.strftime("%d-%m-%Y")
                    context["description"] = holiday.description

                    rendered_text = frappe.render_template(
                        ack_doc.acknowledgement_text or "", context
                    )

                    log = frappe.get_doc(
                        {
                            "doctype": "Acknowledgement Log",
                            "acknowledgement": ack_doc.name,
                            "for_user": emp.user_id,
                            "subject": ack_doc.acknowledgement_title,
                            "message": rendered_text,
                            "read": 0,
                        }
                    )
                    log.insert(ignore_permissions=True)

    frappe.db.commit()
    print("Upcoming Holiday Acknowledgement Logs created.")
