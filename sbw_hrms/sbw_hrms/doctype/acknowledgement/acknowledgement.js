// Copyright (c) 2024, sanskar technolab and contributors
// For license information, please see license.txt

frappe.ui.form.on("Acknowledgement", {
  acknowledgement_status(frm) {
    if (frm.doc.acknowledgement_status === "DeActive") {
      frm.set_value("deactivation_date", frappe.datetime.get_today());
    }
  },
  repeat_type: function (frm) {
    frm.set_value('date', '');
    frm.set_value('day', '');
    frm.set_value('custom_recurrence', "");
    frm.set_value('repeat_every', '');
  },
  refresh: function (frm) {
    frm.fields_dict.date.datepicker.update({
      minDate: new Date(frappe.datetime.get_today()),
    });




    frm.add_custom_button(__('Create Acknowledgement Logs'), function () {
      frm.call('create_acknowledgement_logs_once')
        .then(r => {
          if (r.message) {
            console.log(r.message);
            frappe.msgprint(r.message);
          }
        })
        .catch(err => {
          frappe.show_alert({
            message: __('Error creating acknowledgement logs: {0}', [err.message]),
            indicator: 'red'
          });
        });
    });

  },
  validate: function (frm) {
    if ((frm.doc.repeat_type === "Weekly" && frm.doc.day) || (frm.doc.custom_recurrence === "Week" && frm.doc.day)) {
      const selected_day = frm.doc.day; // e.g., "Monday"
      const date = frappe.datetime.str_to_obj(frm.doc.date);
      const day_number = date.getDay(); // 0=Sunday, 1=Monday, ..., 6=Saturday
      const required_day_number = getDayIndex(selected_day);

      if (day_number !== required_day_number) {
        frappe.throw(`Selected Route Date must be a ${selected_day}. Please select the correct date.`);
      }

      if (day_number !== required_day_number) {
        frappe.throw(`Selected Route Date must be a ${selected_day}. Please select the correct date.`);
      }
    }

  },
});

function getDayIndex(dayName) {
  const days = {
    "Sunday": 0,
    "Monday": 1,
    "Tuesday": 2,
    "Wednesday": 3,
    "Thursday": 4,
    "Friday": 5,
    "Saturday": 6
  };
  return days[dayName];
}
