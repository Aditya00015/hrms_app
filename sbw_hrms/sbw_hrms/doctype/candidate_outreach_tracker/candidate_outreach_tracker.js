// Copyright (c) 2025, sanskar technolab and contributors
// For license information, please see license.txt

frappe.ui.form.on('Candidate Outreach Tracker', {
  refresh (frm) {
    if (!frm.is_new()) {
      frm.add_custom_button(__('Create Job Applicant'), () => {
        frappe.model.open_mapped_doc({
          method: "sbw_hrms.sbw_hrms.doctype.candidate_outreach_tracker.candidate_outreach_tracker.create_job_applicant",
          frm: frm,
        })
      })
    }
  }
})
