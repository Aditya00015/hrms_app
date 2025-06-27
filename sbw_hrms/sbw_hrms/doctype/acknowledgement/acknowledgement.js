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

      // if (frm.doc.date && frappe.datetime.get_today() === frm.doc.date) {
      //       frm.add_custom_button(__('Create Visit'), function () {
      //           frm.call('create_events_for_leads')
      //               .then(r => {
      //                   if (r.message) {
      //                       if (r.message) {
      //                           frappe.msgprint(r.message); // full HTML message
      //                       }
      //                   }
      //               })
      //               .catch(err => {
      //                   frappe.show_alert({
      //                       message: __('Error creating visit events: {0}', [err.message]),
      //                       indicator: 'red'
      //                   });
      //               }
      //               );
      //       })
      //   }


  }
});
