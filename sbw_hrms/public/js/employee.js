frappe.ui.form.on('Employee', {
    refresh: function (frm) {
        frm.add_custom_button(__('Assign Salary Structure'), function () {
            frappe.call({
                method: 'sbw_hrms.public.py.customEmployee.salary_structure_assignment',
                args: {
                    source_name: frm.doc.name
                },
                callback: function (r) {
                    if (r.message) {
                        frappe.msgprint(r.message);
                        frm.reload_doc();
                    }
                }
            });
        }, __('Utilities'));
    },
});


