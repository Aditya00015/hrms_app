const debounceTimers = {};
function debounceValidate(fieldname, callback, delay = 500) {
    if (debounceTimers[fieldname]) clearTimeout(debounceTimers[fieldname]);

    debounceTimers[fieldname] = setTimeout(() => {
        callback();
    }, delay);
}

frappe.ui.form.on('Attendance Request', {
    employee: function(frm) {
        if (frm.doc.employee && frm.doc.from_date) {
            frappe.call({
                method: "sbw_hrms.public.py.attendance_request.get_employee_shift",
                args: {
                    employee: frm.doc.employee,
                },
                callback: function(r) {
                    if (r.message) {
                        frm.set_value("shift", r.message);
                    } else {
                        frm.set_value("shift", "");
                        frappe.msgprint(__("No valid shift found for this employee."));
                    }
                }
            });
        }
    },
    custom_full_day: function (frm) {
        frm.set_value('custom_from_time', '');
        frm.set_value('custom_to_time', '');
        frm.set_value('custom_duration', '');
    },
    refresh: function (frm) {
        frm.fields_dict.from_date.datepicker.update({
            minDate: new Date(frappe.datetime.get_today()),
        });
        frm.fields_dict.to_date.datepicker.update({
            minDate: new Date(frappe.datetime.get_today()),
        });
    },
    from_date: function (frm) {
        frm.trigger("toggle_time_and_calculate");
        frm.trigger("toggle_time_fields");

        if (frm.doc.to_date) {
            debounceValidate("from_date", () => {
                if (frm.doc.from_date >= frm.doc.to_date) {
                    frm.set_value('to_date', null);
                    frappe.throw(__('From Date must be before To Date'));
                }
            });
        }
    },
    to_date: function (frm) {
        frm.trigger("toggle_time_and_calculate");
        frm.trigger("toggle_time_fields");

        if (!frm.doc.to_date) return;
        if (frm.doc.from_date) {
            debounceValidate("from_date", () => {
                if (frm.doc.from_date > frm.doc.to_date) {
                    frm.set_value('to_date', null);
                    frappe.throw(__('To Date must be after From Date'));
                }
            });
        } else {
            frm.set_value('to_date', null);
            frappe.throw(__('Please select From Date first'));
        }
    },
    custom_from_time: function (frm) {
        frm.trigger("calculate_duration_hours");


        if (frm.doc.custom_to_time) {
            debounceValidate("custom_from_time", () => {
                if (frm.doc.custom_from_time >= frm.doc.custom_to_time) {
                    frm.set_value('custom_from_time', null);
                    frappe.throw(__('From Time must be before To Time'));
                }
            });
        }
    },
    custom_to_time: function (frm) {
        frm.trigger("calculate_duration_hours");

        if (!frm.doc.custom_to_time) return;

        if (frm.doc.custom_from_time) {
            debounceValidate("custom_from_time", () => {
                if (frm.doc.custom_from_time >= frm.doc.custom_to_time) {
                    frm.set_value('custom_to_time', null);
                    frappe.throw(__('To Time must be after From Time'));
                }
            })
        } else {
            frm.set_value('custom_to_time', null);
            frappe.throw(__('Please select From Time first'));
        }
    },
    toggle_time_fields: function (frm) {
        if (frm.doc.from_date && frm.doc.to_date && frm.doc.from_date === frm.doc.to_date) {
            frm.set_df_property("custom_full_day", "hidden", 0);
            frm.set_df_property("custom_from_time", "hidden", 0);
            frm.set_df_property("custom_to_time", "hidden", 0);
        } else {
            frm.set_df_property("custom_full_day", "hidden", 1);
            frm.set_df_property("custom_from_time", "hidden", 1);
            frm.set_df_property("custom_to_time", "hidden", 1);
        }
    },
    onload: function (frm) {
        frm.trigger("toggle_time_fields");
    },

    toggle_time_and_calculate: function (frm) {
        if (frm.doc.from_date && frm.doc.to_date) {
            let from = frappe.datetime.str_to_obj(frm.doc.from_date);
            let to = frappe.datetime.str_to_obj(frm.doc.to_date);

            if (frappe.datetime.obj_to_str(from) !== frappe.datetime.obj_to_str(to)) {
                frm.set_df_property("custom_from_time", "hidden", 1);
                frm.set_df_property("custom_to_time", "hidden", 1);
                frm.set_df_property("custom_full_day", "hidden", 1);

                let days = frappe.datetime.get_day_diff(to, from) + 1; 
                console.log(days);

                if (days < 0) {
                    frm.set_value("custom_duration", "");
                    return; 
                }
                frm.set_value("custom_duration", days + " Days");
            } else {
                frm.set_df_property("custom_from_time", "hidden", 0);
                frm.set_df_property("custom_to_time", "hidden", 0);
                frm.set_df_property("custom_full_day", "hidden", 0);

                frm.set_value("custom_duration", "");
            }
        }
    },

    calculate_duration_hours: function (frm) {
        if (frm.doc.from_date && frm.doc.to_date &&
            frm.doc.custom_from_time && frm.doc.custom_to_time) {

            let from_datetime = frappe.datetime.str_to_obj(frm.doc.from_date + " " + frm.doc.custom_from_time);
            let to_datetime = frappe.datetime.str_to_obj(frm.doc.to_date + " " + frm.doc.custom_to_time);

            let diff_hours = frappe.datetime.get_hour_diff(to_datetime, from_datetime);

            if (diff_hours < 0) {
                frm.set_value("custom_duration", "");
                return;
            }

            frm.set_value("custom_duration", diff_hours + " Hours");
        }
    }

});
