frappe.ui.form.on('Appointment', {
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
            frm.save()
        }
    },
    refresh:function(frm){
        if (frm.doc.workflow_state === "Approved" || frm.doc.workflow_state === "Visitor Checkin"  || frm.doc.workflow_state === "Visitor Checkout") {
            frm.set_df_property("custom_rfid_no", 'reqd', 1);
            frm.refresh_field("custom_rfid_no")
            // frm.save();
        }
    }
    
//   validate: function (frm) {
//         const scheduledTime = frm.doc.scheduled_time;
//         const customScheduledToTime = frm.doc.custom_scheduled_to_time;

//         if (scheduledTime && customScheduledToTime) {
//             const scheduledDate = frappe.datetime.str_to_obj(scheduledTime).toISOString().split('T')[0];
//             const customScheduledDate = frappe.datetime.str_to_obj(customScheduledToTime).toISOString().split('T')[0];

//             if (scheduledDate !== customScheduledDate) {
//                 frappe.msgprint({
//                     title: __('Invalid Date Selection'),
//                     message: __('Scheduled From and To Time must be on the same date.'),
//                     indicator: 'red'
//                 });
//                 frappe.validated = false; 
//                 return;
//             }
//         }

//         const todayDate = frappe.datetime.now_date(); 
//         const scheduledDate = frappe.datetime.str_to_obj(scheduledTime).toISOString().split('T')[0];

//         if (scheduledDate !== todayDate) {
//             frm.set_value('status', 'Scheduled'); 
//         } else {
//             frm.set_value('status', 'Open'); 
//         }
//     }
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