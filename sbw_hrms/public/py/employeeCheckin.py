import frappe
from frappe import _
import ast
from frappe.model.document import Document
from hrms.hr.utils import (
	set_geolocation_from_coordinates,
)


class CustomEmployeeCheckin(Document):
    def validate(self):
        employee_branch = frappe.db.get_value("Employee", self.employee, "branch")
        predefined_coordinates_str = frappe.db.get_value("Branch", employee_branch, "custom_latitudes_and_longitudes")
        predefined_coordinates = ast.literal_eval(predefined_coordinates_str) if predefined_coordinates_str else []
        if self.latitude is None or self.longitude is None:
            frappe.msgprint(_("Error: Employee's latitude or longitude is None. Cannot perform the comparison."))
            return
        tolerance = 0.0001  
        match_found = False
        for lat, lng in predefined_coordinates:
            if lat is None or lng is None:
                frappe.msgprint(_("Error: Invalid coordinates found in predefined location."))
                continue
            if abs(self.latitude - lat) < tolerance and abs(self.longitude - lng) < tolerance:
                match_found = True
                break
        if not match_found:
            if self.log_type == "IN":
                frappe.msgprint(_("Error: You have checked in from outside the preferred location."))
            elif self.log_type == "OUT":
                frappe.msgprint(_("Error: You have checked out from outside the preferred location."))
            else:
                frappe.msgprint(_("Checkin Error: You are not within the Branch location."))
        self.set_geolocation()


    @frappe.whitelist()
    def set_geolocation(self):
        set_geolocation_from_coordinates(self)
        
