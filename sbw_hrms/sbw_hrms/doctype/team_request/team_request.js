// Copyright (c) 2025, sanskar technolab and contributors
// For license information, please see license.txt

frappe.ui.form.on('Team Request', {
  onload (frm) {
    if (frm.is_new()) {
      frm.set_value('employee', 'HR-EMP-00001')
      frm.refresh_field(employee)
    }
  }
})
