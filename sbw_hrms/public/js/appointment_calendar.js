// Copyright (c) 2015, Frappe Technologies Pvt. Ltd.
// License: GNU General Public License v3. See license.txt

frappe.views.calendar["Appointment"] = {
    field_map: {
        start: "scheduled_time", 
        end: "custom_scheduled_to_time",
        id: "name", // Unique identifier for the event (primary key)
        // title: "customer_name", 
        title: "custom_visitor_employee",
    },
    gantt: true, // Set to `false` if you want to display as a regular calendar, not a Gantt chart

    // Filters for fetching relevant events
    // filters: [
    //     {
    //         fieldname: "status",
    //         operator: "!=",
    //         value: "Cancelled" // Optional: Exclude cancelled appointments
    //     }
    // ],

    // Custom options for the calendar
    // get_events_method: "frappe.desk.calendar.get_events", // Default Frappe method to fetch events
};
