// Copyright (c) 2015, Frappe Technologies Pvt. Ltd.
// License: GNU General Public License v3. See license.txt

frappe.views.calendar["Appointment"] = {
    field_map: {
        // Maps the start and end fields for the calendar
        start: "scheduled_time", // Field to determine the start time
        end: "custom_scheduled_to_time", // Field to determine the end time
        // id: "name", // Unique identifier for the event (primary key)
        title: "customer_name", // Title to display on the calendar event
        // allDay: "all_day" // Optional: Boolean field to indicate full-day events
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
