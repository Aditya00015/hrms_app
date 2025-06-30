frappe.query_reports["TEST REPORT"] = {
    filters: [
        {
            fieldname: "sales_person",
            label: "Sales Person",
            fieldtype: "Link",
            options: "Sales Person",
            reqd: 0,
            default: "raj.solanki@silverbluewater.com"
        },
    
        {
            fieldname: "territories_json",
            label: "Territories JSON",
            fieldtype: "Data",
            hidden: 1
        },
    
        ...Array.from({ length: 10 }, (_, i) => ({
            fieldname: `territory_display_${i + 1}`,
            label: `Territory ${i + 1}`,
            fieldtype: "Data",
            read_only: 1
        })),
    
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
    ],
    
    onload: function(report) {
        let sales_person_id = frappe.query_report.get_filter_value("sales_person");
        console.log("On load sales person:", sales_person_id);

        if (sales_person_id) {
            frappe.call({
                method: "silverblue_otp.utils.commonAPIs.get_user_territories_by_sales_person",
                args: { sales_person_id: sales_person_id },
                callback: function(r) {
                    if (r.message) {
                        let territories = r.message;
                
                        frappe.query_report.set_filter_value("territories_json", JSON.stringify(territories));
                
                        for (let i = 1; i <= 10; i++) {
                            frappe.query_report.set_filter_value("territory_display_" + i, "");
                        }
                
                        territories.forEach((t, index) => {
                            if (index < 10) {
                                frappe.query_report.set_filter_value("territory_display_" + (index + 1), t);
                            }
                        });
                    } else {
                        frappe.msgprint("No territories returned.");
                    }
                },
                
                error: function(err) {
                    console.log("API Call Error:", err);
                }
            });
        } else {
            console.log("No sales person selected.");
        }
    }
};
