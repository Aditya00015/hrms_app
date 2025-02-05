frappe.ui.form.on('Employee', {
    refresh: function (frm) {
        if (!frm.is_new()) {
            frm.set_df_property('custom_state_', 'read_only', 1);
            frm.set_df_property('custom_district', 'read_only', 1);
            frm.set_df_property('custom_area', 'read_only', 1);
        }
        frm.fields_dict['custom_country'].df.onchange = function () {
            handleCountrySelection(frm);
        };


        frm.fields_dict['custom_state_'].df.onchange = function () {
            handleStateSelection(frm);
        };


        frm.fields_dict['custom_district'].df.onchange = function () {
            handleDistrictSelection(frm);
        };


        frm.fields_dict['custom_area'].df.onchange = function () {
            handleAreaSelection(frm);
        };
    },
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
                createUserPermission(frm , sales_person_name);
            }
        }
    });
}


function createUserPermission(frm , sales_person_name) {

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


function handleCountrySelection(frm) {
    var country_value = frm.doc.custom_country;

    if (country_value) {
        fetchCountryZoneIdAndFilterStates(frm);

        if (!frm.doc.custom_state_ && !frm.doc.custom_district && !frm.doc.custom_area) {
            updateCountryUniqueId(frm, 'custom_country', 'Country');
        }
    } else {
        frm.set_value('custom_unique_id', '');
    }
}

function handleStateSelection(frm) {
    var state_value = frm.doc.custom_state_;

    if (state_value) {
        fetchStateZoneIdAndFilterDistrict(frm);

        if (!frm.doc.custom_district && !frm.doc.custom_area) {
            updateCustomUniqueId(frm, 'custom_state_', 'States');
        }
    } else {
        frm.set_value('custom_unique_id', '');
    }
}

function handleDistrictSelection(frm) {
    var district_value = frm.doc.custom_district;

    if (district_value) {
        fetchDistrictZoneIdAndFilterArea(frm);

        if (!frm.doc.custom_area) {
            updateCustomUniqueId(frm, 'custom_district', 'Districts');
        }
    } else if (frm.doc.custom_state_) {
        updateCustomUniqueId(frm, 'custom_state_', 'States');
    }
}

function handleAreaSelection(frm) {
    var area_value = frm.doc.custom_area;

    if (area_value) {
        updateCustomUniqueId(frm, 'custom_area', 'Area');
    } else if (frm.doc.custom_district) {
        updateCustomUniqueId(frm, 'custom_district', 'Districts');
    } else if (frm.doc.custom_state_) {
        updateCustomUniqueId(frm, 'custom_state_', 'States');
    } else {
        frm.set_value('custom_unique_id', '');
    }
}

function fetchStateZoneIdAndFilterDistrict(frm) {
    var state_value = frm.doc.custom_state_;

    if (state_value) {
        frappe.call({
            method: 'frappe.client.get',
            args: {
                doctype: 'States',
                name: state_value
            },
            callback: function (r) {
                if (r.message && r.message.state_zone_list) {
                    var state_zone_id = r.message.state_zone_list.map(zone => zone.state_zone_id);

                    frm.set_query('custom_district', function () {
                        return {
                            filters: {
                                'state_zone': ['in', state_zone_id]
                            }
                        };
                    });

                    frm.refresh_field('custom_district');
                }
            }
        });
    }
}

function fetchCountryZoneIdAndFilterStates(frm) {
    var country_value = frm.doc.custom_country;

    if (country_value) {
        frappe.call({
            method: 'frappe.client.get',
            args: {
                doctype: 'Country',
                name: country_value
            },
            callback: function (r) {
                if (r.message && r.message.custom_country_zone_list) {
                    var country_zone_ids = r.message.custom_country_zone_list.map(zone => zone.country_zone);

                    frm.set_query('custom_state_', function () {
                        return {
                            filters: {
                                'country_zone': ['in', country_zone_ids]
                            }
                        };
                    });

                    frm.refresh_field('custom_state_');
                }
            }
        });
    }
}


function fetchDistrictZoneIdAndFilterArea(frm) {
    var district_value = frm.doc.custom_district;

    if (district_value) {
        frappe.call({
            method: 'frappe.client.get',
            args: {
                doctype: 'Districts',
                name: district_value
            },
            callback: function (r) {
                if (r.message && r.message.district_zone_list) {
                    var district_zone_id = r.message.district_zone_list.map(zone => zone.district_zone_id);

                    frm.set_query('custom_area', function () {
                        return {
                            filters: {
                                'district_zone': ['in', district_zone_id]
                            }
                        };
                    });

                    frm.refresh_field('custom_area');
                }
            }
        });
    }
}

function updateCustomUniqueId(frm, fieldname, doctype_name) {
    var link_value = frm.doc[fieldname];

    if (link_value) {
        frappe.call({
            method: 'frappe.client.get_value',
            args: {
                doctype: doctype_name,
                filters: { 'name': link_value },
                fieldname: 'unique_code'
            },
            callback: function (r) {
                if (r.message) {
                    frm.set_value('custom_unique_id', r.message.unique_code);
                }
            }
        });
    } else {
        frm.set_value('custom_unique_id', '');
    }
}

function updateCountryUniqueId(frm, fieldname, doctype_name) {
    var link_value = frm.doc[fieldname];

    if (link_value) {
        frappe.call({
            method: 'frappe.client.get_value',
            args: {
                doctype: doctype_name,
                filters: { 'name': link_value },
                fieldname: 'custom_country_code'
            },
            callback: function (r) {
                if (r.message) {
                    frm.set_value('custom_unique_id', r.message.custom_country_code);
                }
            }
        });
    } else {
        frm.set_value('custom_unique_id', '');
    }
}
