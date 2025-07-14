


frappe.ui.form.on("Interview", {
    show_feedback_dialog: async function (frm, data) {
        let fields = await frm.events.get_fields_for_feedback();

        let d = new frappe.ui.Dialog({
            title: __("Submit Feedback"),
            fields: [
                {
                    fieldname: "skill_set",
                    fieldtype: "Table",
                    label: __("Skill Assessment"),
                    cannot_add_rows: false,
                    in_editable_grid: true,
                    reqd: 1,
                    fields: fields,
                    data: data,
                },
                {
                    fieldname: "result",
                    fieldtype: "Select",
                    options: ["", "Cleared", "Rejected"],
                    label: __("Result"),
                    reqd: 1,
                },
                {
                    fieldname: "feedback",
                    fieldtype: "Small Text",
                    label: __("Feedback"),
                     reqd: 1,
                },
            ],
            size: "large",
            minimizable: true,
            static: true,
            primary_action: function (values) {
                frappe
                    .call({
                        method: "hrms.hr.doctype.interview.interview.create_interview_feedback",
                        args: {
                            data: values,
                            interview_name: frm.doc.name,
                            interviewer: frappe.session.user,
                            job_applicant: frm.doc.job_applicant,
                        },
                    })
                    .then(() => {
                        frm.refresh();
                    });
                d.hide();
            },
        });
        d.show();
        d.get_close_btn().show();
    },

})