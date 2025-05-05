frappe.ui.form.on('Salary Structure Assignment', {
    validate: function(frm) {
        frappe.call({
            method: "frappe.client.get_value",
            args: {
                doctype: "Salary Structure",
                filters: {
                    name: frm.doc.salary_structure
                },
                fieldname: "custom_percentage_of_basic"
            },
            callback: function(r) {
                if (r.message && frm.doc.custom_cost_to_company) {
                    let percentage = r.message.custom_percentage_of_basic || 0;
                    let base = (frm.doc.custom_cost_to_company * (percentage / 100)) / 12;
                    frm.set_value('base', base.toFixed(2));
                }
            }
        });
    }
});
