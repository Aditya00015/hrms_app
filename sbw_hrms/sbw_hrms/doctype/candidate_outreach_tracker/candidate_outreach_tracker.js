frappe.ui.form.on('Candidate Outreach Tracker', {
  refresh(frm) {
    if (frm.doc.custom_interview_schedule && frm.doc.call_status === "Answered") {
      show_create_applicant_button(frm);
    }
  },

  call_status(frm) {
    frm.set_value('custom_call_response', '');
    frm.set_value('custom_interview_schedule', '');

    if (["Unanswered", "Callback"].includes(frm.doc.call_status)) {
      frm.remove_custom_button(__('Create Job Applicant'));
      return;
    }

    if (frm.doc.call_status === "Answered" && frm.doc.custom_interview_schedule) {
      show_create_applicant_button(frm);
    }
  },

  custom_interview_schedule(frm) {
    if (frm.doc.custom_interview_schedule && frm.doc.call_status === "Answered") {
      show_create_applicant_button(frm);
    } else {
      frm.remove_custom_button(__('Create Job Applicant'));
    }
  }
});

// Helper function
function show_create_applicant_button(frm) {
  frm.add_custom_button(__('Create Job Applicant'), () => {
    frappe.model.open_mapped_doc({
      method: "sbw_hrms.sbw_hrms.doctype.candidate_outreach_tracker.candidate_outreach_tracker.create_job_applicant",
      frm: frm,
    });
  });
}
