import frappe
from frappe.model.document import Document
from erpnext.setup.doctype.employee.employee import Employee
from frappe.model.mapper import get_mapped_doc


class CustomEmployees(Employee):
    pass


@frappe.whitelist()
def salary_structure_assignment(source_name):
    employee = frappe.get_doc("Employee", source_name)

    if not employee.custom_salary_structure or not employee.ctc:
        frappe.throw(
            "Please ensure 'Custom Salary Structure' and 'CTC' are filled in Employee record."
        )

    # Fetch the percentage of basic from the Salary Structure
    percentage = (
        frappe.db.get_value(
            "Salary Structure",
            employee.custom_salary_structure,
            "custom_percentage_of_basic",
        )
        or 0
    )

    # Calculate base
    base = (employee.ctc * (percentage / 100)) / 12

    assignment = frappe.new_doc("Salary Structure Assignment")
    assignment.employee = employee.name
    assignment.salary_structure = employee.custom_salary_structure
    assignment.custom_cost_to_company = employee.ctc
    assignment.from_date = employee.date_of_joining
    assignment.base = round(base, 2)

    assignment.insert()
    assignment.submit()

    return {
        "message": f"Salary Structure Assignment to {assignment.employee} successfully."
    }


import frappe
from frappe.utils import today, add_days, getdate, now


def auto_assign_leads_round_robin():
    """
    Auto-create ToDo for Leads created yesterday,
    assigning them to eligible Telecaller employees in round robin order.
    """
    yesterday = add_days(today(), -1)
    # yesterday = "2025-06-11"

    leads = frappe.get_all(
        "Lead",
        filters={
            "creation": ["between", [f"{yesterday} 00:00:00", f"{yesterday} 23:59:59"]],
            "status": "Lead",
        },
        fields=["name", "lead_name", "email_id", "phone"],
    )
    if not leads:
        frappe.logger().info("No leads found for yesterday.")
        return

    eligible_users = get_eligible_telecallers()

    if not eligible_users:
        frappe.log_error(
            "No eligible Telecaller users found for lead assignment", "Lead Round Robin"
        )
        return

    user_index = 0
    for lead in leads:
        assigned_user = eligible_users[user_index % len(eligible_users)]
        create_todo_for_lead(lead, assigned_user)
        user_index += 1

    frappe.logger().info(
        f"Assigned {len(leads)} leads to {len(eligible_users)} telecallers."
    )


def get_eligible_telecallers():
    """Return list of eligible Telecaller user IDs for assignment."""
    today_date = getdate(today())
    eligible_users = []

    telecaller_users = frappe.get_all(
        "Has Role",
        filters={"role": "Telecaller", "parenttype": "User"},
        fields=["parent"],
    )
    telecaller_user_ids = [u.parent for u in telecaller_users]

    if not telecaller_user_ids:
        return []

    employees = frappe.get_all(
        "Employee",
        filters={"status": "Active", "user_id": ["in", telecaller_user_ids]},
        fields=["name", "user_id", "holiday_list"],
    )

    for emp in employees:
        if not emp.holiday_list:
            continue

        holiday = frappe.get_all(
            "Holiday",
            filters={"parent": emp.holiday_list, "holiday_date": today_date},
            limit=1,
        )
        if holiday:
            continue

        leave = frappe.get_all(
            "Leave Application",
            filters={
                "employee": emp.name,
                "status": "Approved",
                "from_date": ["<=", today_date],
                "to_date": [">=", today_date],
            },
            fields=["half_day"],
            limit=1,
        )
        if leave:
            if not leave[0].half_day:
                continue

        eligible_users.append(emp.user_id)

    return eligible_users


def create_todo_for_lead(lead, user):
    """Create a ToDo for a given lead and user."""
    todo = frappe.get_doc(
        {
            "doctype": "ToDo",
            "owner": user,
            "description": f"Follow up with Lead: {lead.lead_name} ({lead.name})",
            "reference_type": "Lead",
            "reference_name": lead.name,
            "role": "Telecaller",
            "allocated_to": user,
            "assigned_by": frappe.session.user,
            "status": "Open",
            "priority": "Medium",
            "date": today(),
        }
    )
    todo.insert(ignore_permissions=True)
    frappe.db.commit()


# def disable_user_salesperson(doc ,method):
#     if doc.status == "Active" or not doc.user_id:
#         return

#     # Disable User
#     user = frappe.get_doc("User", doc.user_id)
#     print("User ID: \n\n\n\n\n\n\n\n", user)
#     if user.enabled:
#         user.enabled = 0
#         user.save(ignore_permissions=True)
#         frappe.db.commit()

#     # Disable linked Sales Person if exists
#     sales_person = frappe.get_all("Sales Person", filters={"employee": doc.name}, pluck="name")
#     if sales_person:
#         sp_doc = frappe.get_doc("Sales Person", sales_person[0])
#         if sp_doc.enabled:
#             sp_doc.enabled = 0
#             sp_doc.save(ignore_permissions=True)
#             frappe.db.commit()

#     def validate(self):
#         frappe.throw("CustomEmployees")
#         self.update_employee_appointment()
#         super().validate()

#     def update_employee_appointment(self):
#         print("Updating employee appointment...\n\n\n\n\n\n\n\n")
#         if self.custom_from_time and self.custom_to_time:
#             print(f"custom_from_time: {self.custom_from_time}, custom_to_time: {self.custom_to_time}")

#             existing_record = frappe.db.exists(
#                 "Employee Appointment", {"user_name": self.employee_name}
#             )

#             print("existing_record \n\n\n\n\n\n",existing_record)

#             if existing_record:
#                 # If a record exists, update it
#                 appointment_doc = frappe.get_doc("Employee Appointment", existing_record)
#                 appointment_doc.from_time = self.custom_from_time
#                 appointment_doc.to_time = self.custom_to_time
#                 appointment_doc.user_id = self.user_id
#                 appointment_doc.save()
#                 frappe.db.commit(ignore_permission=True)
#             else:
#                 # If no record exists, create a new one
#                 new_appointment = frappe.new_doc("Employee Appointment")
#                 new_appointment.user_name = self.employee_name
#                 new_appointment.user_id = self.user_id  # Assuming user_id is set in Employee
#                 new_appointment.from_time = self.custom_from_time
#                 new_appointment.to_time = self.custom_to_time
#                 new_appointment.insert()
#                 frappe.db.commit(ignore_permission=True)


# class newCustomEmployee(Document):
#     def validate(self):
#         frappe.throw("CustomEmployees")
#         # self.update_employee_appointment()
#         # super().validate()


import frappe
import json
from frappe.utils import nowdate, nowtime


def enqueue_sales_person_sync(doc, method):
    """Enqueue background job with only Employee name."""
    frappe.enqueue(
        "sbw_hrms.public.py.customEmployee.process_sales_person_sync",
        doc_name=doc.name,
        queue="short",
         enqueue_after_commit=True, 
    )


def process_sales_person_sync(doc_name):
    """Run in background: create Sales Person, warehouse, user permission, update parent."""

    if not doc_name:
        frappe.log_error("No doc_name passed to process_sales_person_sync",
                         "Sales Person Sync")
        return

    # Ensure Employee exists in DB
    if not frappe.db.exists("Employee", doc_name):
        frappe.log_error(f"Employee {doc_name} not found in DB",
                         "Sales Person Sync")
        return

    # Re-fetch full Employee doc
    doc = frappe.get_doc("Employee", doc_name)

    if not doc.name:
        return

    # Create Sales Person (and Warehouse) if needed
    if not frappe.db.exists("Sales Person", {"employee": doc.name}):
        create_sales_person_if_needed(doc)

    # Always try to update parent Sales Person (safe checks inside)
    update_parent_sales_person(doc)


def create_sales_person_if_needed(doc):
    """Create Sales Person linked to Employee (and its warehouse)."""

    if not doc.designation:
        return

    designation = frappe.get_value(
        "Designation",
        doc.designation,
        ["custom_is_salesperson", "custom_is_parent_sales_person"],
        as_dict=True,
    )

    if not designation or not designation.custom_is_salesperson:
        return

    # Find parent sales person (manager)
    parent_sales_person = frappe.db.get_value(
        "Sales Person", {"employee": doc.reports_to}, "name"
    )

    # Create Sales Person
    sales_person = frappe.get_doc(
        {
            "doctype": "Sales Person",
            "sales_person_name": doc.employee_name,
            "parent_sales_person": parent_sales_person or "",
            "employee": doc.name,
            "is_group": 1 if designation.custom_is_parent_sales_person else 0,
        }
    )
    sales_person.insert(ignore_permissions=True)
    frappe.db.commit()

    # Create / attach warehouse for this Sales Person
    create_or_link_sales_person_warehouse(
        employee_doc=doc, sales_person_doc=sales_person
    )

    # Create user permission
    create_user_permission_if_applicable(
        doc.user_id, sales_person.name, designation.custom_is_salesperson
    )


def create_or_link_sales_person_warehouse(employee_doc, sales_person_doc):
    """
    1. Find 'Sales Person Transit' warehouse for the employee's company.
    2. Create a child warehouse with name = Sales Person name (if not exists).
    3. Set that warehouse in Sales Person.custom_warehouse.
    """

    company = getattr(employee_doc, "company", None)
    if not company:
        frappe.log_error(
            "Employee has no company, cannot create Sales Person warehouse",
            "Sales Person Warehouse",
        )
        return

    # 1️⃣ Find parent warehouse (Sales Person Transit)
    parent_warehouse = frappe.db.get_value(
        "Warehouse",
        {
            "warehouse_name": "Sales Person Transit",
            "company": company,
            "is_group": 1,
        },
        "name",
    )

    if not parent_warehouse:
        # Fallback: e.g. "Sales Person Transit - GMCPL"
        parent_warehouse = frappe.db.get_value(
            "Warehouse",
            {
                "name": ["like", "Sales Person Transit%"],
                "company": company,
                "is_group": 1,
            },
            "name",
        )

    if not parent_warehouse:
        frappe.log_error(
            f"Parent warehouse 'Sales Person Transit' not found for company {company}",
            "Sales Person Warehouse",
        )
        return

    # 2️⃣ Check if a warehouse already exists for this Sales Person
    existing_warehouse = frappe.db.get_value(
        "Warehouse",
        {
            "warehouse_name": sales_person_doc.sales_person_name,
            "company": company,
        },
        "name",
    )

    if existing_warehouse:
        warehouse_name = existing_warehouse
    else:
        # Create new leaf warehouse
        wh = frappe.get_doc(
            {
                "doctype": "Warehouse",
                "warehouse_name": sales_person_doc.sales_person_name,
                "company": company,
                "parent_warehouse": parent_warehouse,
                "is_group": 0,
            }
        )
        wh.insert(ignore_permissions=True)
        frappe.db.commit()
        warehouse_name = wh.name

    # 3️⃣ Link warehouse to Sales Person (custom_warehouse)
    frappe.db.set_value(
        "Sales Person",
        sales_person_doc.name,
        "custom_warehouse",
        warehouse_name,
    )
    frappe.db.commit()


def update_parent_sales_person(doc):
    """Update parent_sales_person on Sales Person based on Employee.reports_to."""
    parent_sales_person = frappe.db.get_value(
        "Sales Person", {"employee": doc.reports_to}, "name"
    )
    if not parent_sales_person:
        return

    child_sales_person = frappe.db.get_value(
        "Sales Person", {"employee": doc.name}, "name"
    )
    if not child_sales_person:
        return

    frappe.db.set_value(
        "Sales Person", child_sales_person, "parent_sales_person", parent_sales_person
    )
    frappe.db.commit()


def create_user_permission_if_applicable(user_id, sales_person_name, is_salesperson):
    """Create User Permission for Sales Person if needed."""
    if not is_salesperson or not user_id:
        return

    if not frappe.db.exists(
        "User Permission",
        {"user": user_id, "allow": "Sales Person", "for_value": sales_person_name},
    ):
        frappe.get_doc(
            {
                "doctype": "User Permission",
                "user": user_id,
                "allow": "Sales Person",
                "for_value": sales_person_name,
            }
        ).insert(ignore_permissions=True)
        frappe.db.commit()
