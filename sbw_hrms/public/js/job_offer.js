frappe.ui.form.on("Job Offer", {

	designation: function(frm) {
        update_select_terms_requirement(frm);
    },
	refresh(frm) {
		update_select_terms_requirement(frm);	
		if (!frm.is_new()) {
			frappe.contacts.render_address_and_contact(frm);
		} else {
			frappe.contacts.clear_address_and_contact(frm);
		}
	},
})

function update_select_terms_requirement(frm) {
    if (frm.doc.designation) {
        frappe.call({
            method: "frappe.client.get_value",
            args: {
                doctype: "Designation",
                filters: { designation_name: frm.doc.designation },
                fieldname: "custom_is_salesperson"
            },
            callback: function(r) {
                const is_salesperson = r.message?.custom_is_salesperson === 1;
                frm.set_df_property("select_terms", "reqd", is_salesperson);
                frm.refresh_field("select_terms");
            }
        });
    } else {
        frm.set_df_property("select_terms", "reqd", 0);
        frm.refresh_field("select_terms");
    }
}