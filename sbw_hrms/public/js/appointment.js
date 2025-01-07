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
    custom_attendees: function (frm) {
        toggle_attendees_table(frm);
    },
    after_workflow_action: function (frm) {
        if (frm.doc.workflow_state === "Visitor Checkin") {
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
            frm.refresh_field("custom_rfid_no")
            // frm.save()
        }
    },
    refresh:function(frm){
        if (frm.doc.workflow_state === "Approved" || frm.doc.workflow_state === "Visitor Checkin"  || frm.doc.workflow_state === "Closed") {
            frm.set_df_property("custom_rfid_no", 'reqd', 1);
            frm.refresh_field("custom_rfid_no")
            // frm.save();
        }
        if (frm.doc.workflow_state === "Approval Pending" || frm.doc.workflow_state === "Approved" || frm.doc.workflow_state === "Visitor Checkin"  || frm.doc.workflow_state === "Closed") {
            frm.set_df_property("status", 'hidden', 1);

        }
        toggle_attendees_table(frm);



        // frm.add_custom_button(__('Create New Contact'), function () {
        //     // Open a custom dialog box
        //     const dialog = new frappe.ui.Dialog({
        //         title: 'Create New Contact',
        //         fields: [
        //             {
        //                 label: 'First Name',
        //                 fieldname: 'first_name',
        //                 fieldtype: 'Data',
        //                 reqd: 1,
        //             },
        //             {
        //                 label: 'Last Name',
        //                 fieldname: 'last_name',
        //                 fieldtype: 'Data',
        //             },
        //             {
        //                 label: 'Email',
        //                 fieldname: 'email',
        //                 fieldtype: 'Data',
        //                 reqd: 1,
        //             },
        //             {
        //                 label: 'Gender',
        //                 fieldname: 'gender',
        //                 fieldtype: 'Link',
        //                 options: 'Gender', // Corrected property name
        //                 reqd: 1, // This makes the field mandatory
        //             },                    
        //             {
        //                 label: 'Mobile No',
        //                 fieldname: 'mobile_no',
        //                 fieldtype: 'Data',
        //                 reqd: 1,
        //             },
        //         ],
        //         primary_action_label: 'Create Contact',
        //         primary_action: function (data) {
        //             // Create a new Contact record
        //             frappe.call({
        //                 method: 'frappe.client.insert',
        //                 args: {
        //                     doc: {
        //                         doctype: 'Contact',
        //                         first_name: data.first_name,
        //                         last_name: data.last_name,
        //                         gender: data.gender,

        //                         email_ids: [
        //                             {
        //                                 email_id: data.email,
        //                                 is_primary: 1, // Mark as primary email
        //                             },
        //                         ],
        //                         phone_nos: [
        //                             {
        //                                 phone: data.mobile_no,
        //                                 is_primary_mobile_no: 1, // Mark as primary mobile
        //                             },
        //                         ],
        //                     },
        //                 },
        //                 callback: function (response) {
        //                     if (response.message) {
        //                         frappe.msgprint(__('New Contact created successfully!'));
        //                         dialog.hide();
        //                     } else {
        //                         frappe.msgprint(__('Failed to create Contact. Please try again.'));
        //                     }
        //                 },
        //                 error: function (error) {
        //                     frappe.msgprint(__('An error occurred. Please check the console for details.'));
        //                     console.error(error);
        //                 },
        //             });
        //         },
        //     });

        //     dialog.show();
        // }); // Add button under "Actions" group
    },
    
    // validate: function (frm) {
    //     if (!frm.doc.custom_search_by_contact) {
    //         if (!frm.doc.customer_name || !frm.doc.customer_email || !frm.doc.customer_phone_number) {
    //             frappe.msgprint(__('Please provide Customer Name, Email, and Phone Number.'));
    //             frappe.validated = false; // Stop form submission
    //             return;
    //         }

    //         // Check if a Contact with the same email or phone already exists
    //         frappe.call({
    //             method: 'frappe.db.get_list',
    //             args: {
    //                 doctype: 'Contact',
    //                 fields: ['name'],
    //                 filters: [
    //                     [ 'email_id', '=', frm.doc.customer_email],
    //                     ['phone_nos', 'mobile_no', '=', frm.doc.customer_phone_number],
    //                 ],
    //             },
    //             callback: function (res) {
    //                 if (res.message && res.message.length > 0) {
    //                     // Contact already exists, link it
    //                     frappe.msgprint(__('A Contact with the same details already exists.'));
    //                     // frm.set_value('custom_search_by_contact', res.message[0].name);
    //                 } else {
    //                     // Create a new Contact entry if none exists
    //                     frappe.call({
    //                         method: 'frappe.client.insert',
    //                         args: {
    //                             doc: {
    //                                 doctype: 'Contact',
    //                                 first_name: frm.doc.customer_name,
    //                                 last_name: frm.doc.custom_last_name,
    //                                 gender: frm.doc.custom_gender,
    //                                 email_ids: [
    //                                     {
    //                                         email_id: frm.doc.customer_email,
    //                                         is_primary: 1, // Set as the primary email
    //                                     },
    //                                 ],
    //                                 phone_nos: [
    //                                     {
    //                                         phone: frm.doc.customer_phone_number,
    //                                         is_primary_mobile_no: 1, // Set as the primary phone number
    //                                     },
    //                                 ],
    //                             },
    //                         },
    //                         callback: function (response) {
    //                             if (response && response.message) {
    //                                 frappe.msgprint(__('New Contact created successfully.'));
    //                                 // frm.set_value('custom_search_by_contact', response.message.name); // Link the new Contact
    //                             } else {
    //                                 frappe.msgprint(__('Failed to create a new Contact.'));
    //                                 frappe.validated = false; // Stop form submission
    //                             }
    //                         },
    //                     });
    //                 }
    //             },
    //         });
    //     }
    // },

});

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