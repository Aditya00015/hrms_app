frappe.ui.form.on('Appointment', {

    
    custom_search_by_contact: function (frm) {
        if (frm.doc.custom_search_by_contact) {
            // Fetch the selected contact's details
            frappe.db.get_doc('Contact', frm.doc.custom_search_by_contact)
                .then(contact => {
                    if (contact) {
                        // Set fetched details into the appointment doc
                        frm.set_value('customer_name', contact.first_name);
                        frm.set_value('custom_last_name', contact.last_name);
                        frm.set_value('customer_email', contact.email_id);
                        frm.set_value('custom_gender', contact.gender);
                        frm.set_value('customer_phone_number', contact.mobile_no);
                    }
                })
                .catch(error => {
                    frappe.msgprint(__('Unable to fetch contact details.'));
                    console.error(error);
                });
        }
      
    },

    custom_appointmentwith: function (frm) {
        if (frm.doc.custom_appointmentwith) {
            frm.call("validate_employee_and_slots")
        
        }
    },
    
    custom_attendees: function (frm) {
        toggle_attendees_table(frm);
    },
    before_workflow_action: function (frm) {
        // Check if the workflow state is being set to "Visitor Checkin"
        if (frm.doc.workflow_state === "Approved") {
            // Check if custom_rfid_no is empty
            if (!frm.doc.custom_rfid_no) {

                // Throw an error to prevent the workflow transition
                frappe.throw(__('RFID Number is required before Visitor Checkin'));
            }
        }
    },

    after_workflow_action: function (frm) {
      
        if (frm.doc.workflow_state === "Visitor Checkin" && frm.doc.custom_rfid_no) {
            // Set current time in custom_visitor_checkin field
            const currentTime = frappe.datetime.now_datetime();
            frm.set_value("custom_visitor_checkin", currentTime);
            frm.save();
        } 
        else if (frm.doc.workflow_state === "Closed") {
            const currentTime = frappe.datetime.now_datetime();
            frm.set_value("custom_visitor_checkout", currentTime);    
            // frm.set_value("status", "Closed");
            frm.save(); 
        } else if (frm.doc.workflow_state === "Approved") {
            frm.set_df_property("custom_rfid_no", 'reqd', 1);
            frm.set_df_property("custom_rfid_no", 'hidden', 0);
            frm.refresh_field("custom_rfid_no")
            // frm.save()
        }
    },
    refresh:function(frm){
        if (frm.doc.workflow_state === "Approved" || frm.doc.workflow_state === "Visitor Checkin"  || frm.doc.workflow_state === "Closed") {
            frm.set_df_property("custom_rfid_no", 'reqd', 1);
            frm.set_df_property("custom_rfid_no", 'hidden', 0);
            frm.refresh_field("custom_rfid_no")
            // frm.save();
        }
        if (frm.doc.workflow_state === "Approval Pending" || frm.doc.workflow_state === "Approved" || frm.doc.workflow_state === "Visitor Checkin"  || frm.doc.workflow_state === "Closed") {
            frm.set_df_property("status", 'hidden', 1);

        }
        toggle_attendees_table(frm);
       

        // if (frm.doc.scheduled_time) {
        //  console.log("scheduled_time");        
        // }

    },
    scheduled_time:function(frm){
        validate_scheduled_dates(frm);
    },
    custom_scheduled_to_time:function(frm){
        validate_scheduled_dates(frm);
    }
    


});

function validate_scheduled_dates(frm) {
    if (frm.doc.scheduled_time && frm.doc.custom_scheduled_to_time) {
        const scheduledDate = extractDate(frm.doc.scheduled_time);
        const customScheduledDate = extractDate(frm.doc.custom_scheduled_to_time);

        // Check if dates are different
        if (scheduledDate !== customScheduledDate) {
            frappe.msgprint({
                title: __("Error"),
                message: __("Scheduled From and To Time must be on the same date."),
                indicator: "red",
            });

            // Clear the incorrect value
            frm.set_value("custom_scheduled_to_time", null);
        }
    }
}

// Helper function to extract the date part from a datetime string
function extractDate(datetime) {
    const date = new Date(datetime);
    // Return date in YYYY-MM-DD format
    return date.toISOString().split("T")[0];
}

function toggle_attendees_table(frm) {
    if (frm.doc.custom_attendees.trim() === "Yes") {
        frm.set_df_property("custom_attendees_list", "hidden", 0);
        frm.refresh_field("custom_attendees_list");
    } else if (frm.doc.custom_attendees.trim() === "No") {
        frm.set_df_property("custom_attendees_list", "hidden", 1);
        frm.refresh_field("custom_attendees_list");
    }
    else {
        frm.set_df_property("custom_attendees_list", "hidden", 1);
        frm.refresh_field("custom_attendees_list");
    }
}


frappe.ui.form.on('Attendees List', {


    search_by_contact: function (frm, cdt, cdn) {
        let row = frappe.get_doc(cdt, cdn);

        if (row.search_by_contact) {
            frappe.db.get_doc('Contact', row.search_by_contact)
                .then(contact => {
                    if (contact) {
                        frappe.model.set_value(cdt, cdn, 'first_name', contact.first_name);
                        frappe.model.set_value(cdt, cdn, 'last_name', contact.last_name);
                        frappe.model.set_value(cdt, cdn, 'phone_number', contact.mobile_no);
                        frappe.model.set_value(cdt, cdn, 'email', contact.email_id);

                        frappe.model.set_value(cdt, cdn, 'gender', contact.gender);

                        frm.refresh_field('attendees_list');
                    }
                })
                .catch(error => {
                    frappe.msgprint(__('Unable to fetch contact details.'));
                    console.error(error);
                });
        }
    },
   
});