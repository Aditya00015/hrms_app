// Copyright (c) 2025, sanskar technolab and contributors
// For license information, please see license.txt

frappe.query_reports["TEST REPORT"] = {
	filters: [
		{
			fieldname: "sales_person",
			label: "Sales Person",
			fieldtype: "Link",
			options: "Sales Person",
			reqd: 0
		},
		{
			fieldname: "territory",
			label: "Territory",
			fieldtype: "MultiSelectList",
			get_data: function(txt) {
				return new Promise(resolve => {
					frappe.call({
						method: "silverblue_otp.utils.commonAPIs.get_user_territories_by_sales_person",
						args: { sales_person_id: "raj.solanki@silverbluewater.com" },
						callback: function (r) {
							if (r.message) {
								resolve(r.message.map(t => ({ value: t, description: t })));
							} else {
								resolve([]);
							}
						}
					});
				});
			}
		},
		{
			fieldname: "from_date",
			label: "From Date",
			fieldtype: "Date",
			default: frappe.datetime.add_months(frappe.datetime.get_today(), -1)
		},
		{
			fieldname: "to_date",
			label: "To Date",
			fieldtype: "Date",
			default: frappe.datetime.get_today()
		}
	]
	
};
