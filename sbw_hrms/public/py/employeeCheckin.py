import frappe
from frappe import _
import ast
from hrms.hr.doctype.employee_checkin.employee_checkin import EmployeeCheckin




class CustomEmployeeCheckin(EmployeeCheckin):
    def validate(self):
        employee = frappe.get_doc("Employee", self.employee)
        
        if employee.designation:
            designation = frappe.get_doc("Designation", employee.designation)
            if not designation.custom_location_binding:
                # Skip branch-based location validation
                return
        

        employee_branch = employee.branch
        predefined_coordinates_str = frappe.db.get_value("Branch", employee_branch, "custom_latitudes_and_longitudes")
        predefined_coordinates = ast.literal_eval(predefined_coordinates_str) if predefined_coordinates_str else []
        employee_checkin_settings = frappe.get_doc("Employee Checkin Settings")
        tolerance = employee_checkin_settings.geolocation_tolerance
        branch_lat_lng_error = employee_checkin_settings.none_branch_latitude_and_longtitude
        checkin_lat_lng_error = employee_checkin_settings.check_in_error_outside_branch_location
        checkout_lat_lng_error = employee_checkin_settings.check_out_error_outside_branch_location
        match_found = False
        for lat, lng in predefined_coordinates:
            if lat is None or lng is None:
                frappe.msgprint(_(f"{branch_lat_lng_error}"))
                continue
            if abs(self.latitude - lat) < tolerance and abs(self.longitude - lng) < tolerance:
                match_found = True
                break
        if not match_found:
            if self.log_type == "IN":
                frappe.throw(_(f"{checkin_lat_lng_error}"))
            elif self.log_type == "OUT":
                frappe.throw(_(f"{checkout_lat_lng_error}"))
            else:
                frappe.msgprint(_("Checkin Error: You are not within the Branch location."))
        super().validate()
        
    

