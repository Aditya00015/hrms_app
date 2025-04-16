frappe.ui.form.on('Employee', {
    after_save: function (frm) {

        checkIfEmployeeLinkedWithSalesPerson(frm, function (isLinked) {
            if (isLinked) {
                console.log("Sales Person already exists for this employee.");
            } else {
                checkAndCreateSalesPerson(frm);
            }
        });


        if (frm.doc.reports_to !== frm._old_reports_to) {
            updateParentSalesPerson(frm);

            frm._old_reports_to = frm.doc.reports_to;
        }

    },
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
    



    onload: function (frm) {

        frm._old_reports_to = frm.doc.reports_to;

    }

});

function updateParentSalesPerson(frm) {
    var reports_to = frm.doc.reports_to;

    if (reports_to) {

        frappe.call({
            method: 'frappe.client.get_list',
            args: {
                doctype: 'Sales Person',
                fields: ['name'],
                filters: { 'employee': reports_to }
            },
            callback: function (r) {
                if (r.message && r.message.length > 0) {
                    var new_parent_sales_person = r.message[0].name;

                    frappe.call({
                        method: 'frappe.client.get_list',
                        args: {
                            doctype: 'Sales Person',
                            fields: ['name'],
                            filters: { 'employee': frm.doc.name }
                        },
                        callback: function (r) {
                            if (r.message && r.message.length > 0) {
                                var sales_person_name = r.message[0].name;


                                frappe.call({
                                    method: 'frappe.client.set_value',
                                    args: {
                                        doctype: 'Sales Person',
                                        name: sales_person_name,
                                        fieldname: 'parent_sales_person',
                                        value: new_parent_sales_person
                                    },
                                    callback: function (r) {
                                        if (r.message) {
                                            frappe.show_alert(__('Sales Person parent updated successfully.'));
                                        }
                                    }
                                });
                            }
                        }
                    });
                }
            }
        });
    }
}

function checkIfEmployeeLinkedWithSalesPerson(frm, callback) {
    console.log("Checking if employee is linked with Sales Person...");

    frappe.call({
        method: 'frappe.client.get_value',
        args: {
            doctype: 'Sales Person',
            filters: { 'employee': frm.doc.name },
            fieldname: 'name'
        },
        callback: function (r) {
            if (r.message && r.message.name) {

                callback(true);
            } else {

                callback(false);
            }
        }
    });
}

function checkAndCreateSalesPerson(frm) {
    var designation = frm.doc.designation;

    if (designation) {
        frappe.call({
            method: 'frappe.client.get_value',
            args: {
                doctype: 'Designation',
                filters: { 'name': designation },
                fieldname: ['custom_is_salesperson', 'custom_is_parent_sales_person']
            },
            callback: function (r) {
                if (r.message && r.message.custom_is_salesperson) {

                    getParentSalesPerson(frm, function (parent_sales_person) {

                        createSalesPerson(frm, parent_sales_person, r.message.custom_is_parent_sales_person);
                    });
                }
            }
        });
    }
}

function getParentSalesPerson(frm, callback) {
    frappe.call({
        method: 'frappe.client.get_list',
        args: {
            doctype: 'Sales Person',
            fields: ['name'],
            filters: { 'employee': frm.doc.reports_to }
        },
        callback: function (r) {
            if (r.message && r.message.length > 0) {

                callback(r.message[0].name);
            } else {

                callback(null);
            }
        }
    });
}

function createSalesPerson(frm, parent_sales_person, is_parent_sales_person) {
    frappe.call({
        method: 'frappe.client.insert',
        args: {
            doc: {
                doctype: 'Sales Person',
                sales_person_name: frm.doc.employee_name,
                parent_sales_person: parent_sales_person || '',
                employee: frm.doc.name,
                is_group: is_parent_sales_person ? 1 : 0
            }
        },
        callback: function (r) {
            if (r.message) {
                frappe.show_alert(__('Sales Person record Created successfully.'));
                var sales_person_name = r.message.name
                createUserPermission(frm, sales_person_name);
            }
        }
    });
}


function createUserPermission(frm, sales_person_name) {

    frappe.call({
        method: 'frappe.client.get_value',
        args: {
            doctype: 'Designation',
            filters: { 'name': frm.doc.designation },
            fieldname: 'custom_is_salesperson'
        },
        callback: function (r) {
            if (r.message && r.message.custom_is_salesperson) {

                frappe.call({
                    method: 'frappe.client.insert',
                    args: {
                        doc: {
                            doctype: 'User Permission',
                            user: frm.doc.user_id,
                            allow: 'Sales Person',
                            for_value: sales_person_name
                        }
                    },
                    callback: function (r) {
                        if (r.message) {
                            frappe.msgprint(__('User Permission entry created successfully.'));
                        }
                    }
                });
            } else {

                console.log("Designation does not have 'custom_is_salesperson' ticked. No User Permission created.");
            }
        }
    });
}


