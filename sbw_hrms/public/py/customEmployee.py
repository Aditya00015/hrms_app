import frappe
from frappe.model.document import Document
from erpnext.setup.doctype.employee.employee import Employee
from frappe.model.mapper import get_mapped_doc


class CustomEmployees(Employee):
    pass
  
# @frappe.whitelist()
# def salary_structure_assignment(source_name):
#     employee = frappe.get_doc("Employee", source_name)

#     if not employee.custom_salary_structure or not employee.ctc:
#         frappe.throw(
#             "Please ensure 'Custom Salary Structure' and 'CTC' are filled in Employee record."
#         )

#     # Fetch the percentage of basic from the Salary Structure
#     percentage = (
#         frappe.db.get_value(
#             "Salary Structure",
#             employee.custom_salary_structure,
#             "custom_percentage_of_basic",
#         )
#         or 0
#     )

#     # Calculate base
#     base = (employee.ctc * (percentage / 100)) / 12

#     assignment = frappe.new_doc("Salary Structure Assignment")
#     assignment.employee = employee.name
#     assignment.salary_structure = employee.custom_salary_structure
#     assignment.custom_cost_to_company = employee.ctc
#     assignment.from_date = employee.date_of_joining
#     assignment.base = round(base, 2)

#     assignment.insert()
#     assignment.submit()

#     return {
#         "message": f"Salary Structure Assignment to {assignment.employee} successfully."
#     }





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
