// Copyright (c) 2025, sanskar technolab and contributors
// For license information, please see license.txt

frappe.query_reports["Employees Without Checkin-Checkout"] = {
	"filters": [
        {
            fieldname: "date",
            label: __("Date"),
            fieldtype: "Date",
            reqd: 1,
            default: frappe.datetime.get_today()
        },
        {
            fieldname: "employee",
            label: __("Employee"),
            fieldtype: "Link",
            options: "Employee",
        }
    ]
};
