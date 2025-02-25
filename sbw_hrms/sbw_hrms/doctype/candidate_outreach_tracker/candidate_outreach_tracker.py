# Copyright (c) 2025, sanskar technolab and contributors
# For license information, please see license.txt

import frappe
from silverblue_otp.utils.commonAPIs import logged_in_user_details
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc


class CandidateOutreachTracker(Document):
    def validate(self):
        if self.mobile_number:
            mobile_number_str = str(self.mobile_number) 
           
            if len(mobile_number_str) != 10:
                frappe.throw("Invalid Mobile Number. Please enter a 10-digit number.")



    @frappe.whitelist()
    def loggedInEmpId(self):
        user_id = frappe.session.user
        details = logged_in_user_details(user_id)
        return details.get("employee")



@frappe.whitelist()
def create_job_applicant(source_name):
    job_applicant = get_mapped_doc(
        "Candidate Outreach Tracker",
        source_name,
        {
            "Candidate Outreach Tracker": {
                "doctype": "Job Applicant",
                "field_map": {
                    "reached_out_to": "applicant_name",
                    "mobile_number": "phone_number",
                    "job_title": "job_title",
                },
            }
        },
    )

    return job_applicant
