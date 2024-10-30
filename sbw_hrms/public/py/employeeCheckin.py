import frappe
from frappe.model.document import Document
from frappe import _
from hrms.hr.doctype.employee_checkin import employee_checkin

class CustomEmployeeCheckin(Document):
    def before_save(self):
        employee_branch = frappe.db.get_value("Employee", self.employee, "branch")
        branch_lat = frappe.db.get_value("Branch", employee_branch, "custom_latitude")
        branch_lng = frappe.db.get_value("Branch", employee_branch, "custom_longitude")
        if self.latitude != float(branch_lat) and self.longitude != float(branch_lng):
            frappe.throw("Latitude & Longitude are not matching!")