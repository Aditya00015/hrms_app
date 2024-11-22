// Copyright (c) 2024, sanskar technolab and contributors
// For license information, please see license.txt

frappe.ui.form.on("Acknowledgement", {
  acknowledgement_status(frm) {
    if (frm.doc.acknowledgement_status === "DeActive") {
      frm.set_value("deactivation_date", frappe.datetime.get_today());
    }
  },
});
