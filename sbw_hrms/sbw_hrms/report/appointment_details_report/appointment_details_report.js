// Copyright (c) 2025, sanskar technolab and contributors
// For license information, please see license.txt

frappe.query_reports["Appointment Details Report"] = {
	"filters": [
		{
			"fieldname": "from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
		},
		{
			"fieldname": "to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
		},
		{
			"fieldname": "employee",
            "label": __("Employee"),
            "fieldtype": "Link",
            "options": "Employee Appointment",
		}
	],
	"formatter": function (value, row, column, data, default_formatter) {
        if (column.fieldname === "view") {
            if (data.name) {
                value = `<button class="btn btn-primary btn-xs" onclick="window.open('/app/appointment/${data.name}', '_blank')">View</button>`;
            } else {
                value = `<button class="btn btn-primary btn-xs" disabled>View</button>`;
            }
            return value;
        }
        return default_formatter(value, row, column, data);
    },
};
