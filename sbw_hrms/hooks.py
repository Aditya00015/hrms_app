app_name = "sbw_hrms"
app_title = "sbw hrms"
app_publisher = "sanskar technolab"
app_description = "sbw hrms"
app_email = "deep@sanskartechnolab.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "sbw_hrms",
# 		"logo": "/assets/sbw_hrms/logo.png",
# 		"title": "sbw hrms",
# 		"route": "/sbw_hrms",
# 		"has_permission": "sbw_hrms.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/sbw_hrms/css/sbw_hrms.css"
# app_include_js = "/assets/sbw_hrms/js/sbw_hrms.js"

# include js, css files in header of web template
# web_include_css = "/assets/sbw_hrms/css/sbw_hrms.css"
# web_include_js = "/assets/sbw_hrms/js/sbw_hrms.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "sbw_hrms/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
    "Employee": "public/js/employee.js",
    "Branch": "public/js/branch.js",
    "Appointment": "public/js/appointment.js",
    "Salary Structure Assignment": "public/js/salary_structure_assignment.js",
    "Job Offer": "public/js/job_offer.js",
    "Interview": "public/js/interview.js",
    "Attendance Request": "public/js/attendance_request.js"
}

# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
doctype_calendar_js = {"Appointment": "public/js/appointment_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "sbw_hrms/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "sbw_hrms.utils.jinja_methods",
# 	"filters": "sbw_hrms.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "sbw_hrms.install.before_install"
# after_install = "sbw_hrms.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "sbw_hrms.uninstall.before_uninstall"
# after_uninstall = "sbw_hrms.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "sbw_hrms.utils.before_app_install"
# after_app_install = "sbw_hrms.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "sbw_hrms.utils.before_app_uninstall"
# after_app_uninstall = "sbw_hrms.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "sbw_hrms.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

override_doctype_class = {
    "Employee Checkin": "sbw_hrms.public.py.employeeCheckin.CustomEmployeeCheckin",
    "Appointment": "sbw_hrms.public.py.appointment.customAppointment",
    "Employee": "sbw_hrms.public.py.customEmployee.CustomEmployees",
    "Job Offer": "sbw_hrms.public.py.job_offer.CustomJobOffer",
    "Shift Type": "sbw_hrms.public.py.shift_type.CustomShiftType",
    "Attendance Request": "sbw_hrms.public.py.attendance_request.CustomAttendanceRequest",
}

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
     "Employee": {
        "after_insert": "sbw_hrms.public.py.customEmployee.enqueue_sales_person_sync",
        "on_update": "sbw_hrms.public.py.customEmployee.enqueue_sales_person_sync",
    },
}

# Scheduled Tasks
# ---------------


scheduler_events = {
    "update_repeat_acknowledgement": {
        "0 7 * * *": [
            "sbw_hrms.sbw_hrms.doctype.acknowledgement.acknowledgement.update_repeat_acknowledgement"
        ]
    },
    #  "update_repeat_acknowledgement": {
    #     "20 7 * * *": [
    #         "sbw_hrms.public.py.customEmployee.auto_assign_leads_round_robin"
    #     ]
    # },
    "daily": [
        "sbw_hrms.public.py.shift_type.update_payroll_dates",
        # "sbw_hrms.public.py.shift_type.update_last_sync_of_checkin",
    ],
    # "all": [
    # 	"sbw_hrms.tasks.all"
    # ],
    # 	"daily": [
    # 		"sbw_hrms.tasks.daily"
    # 	],
    # 	"hourly": [
    # 		"sbw_hrms.tasks.hourly"
    # 	],
    # 	"weekly": [
    # 		"sbw_hrms.tasks.weekly"
    # 	],
    # 	"monthly": [
    # 		"sbw_hrms.tasks.monthly"
    # 	],
}

# Testing
# -------

# before_tests = "sbw_hrms.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "sbw_hrms.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
override_doctype_dashboards = {
    "Job Opening": "sbw_hrms.public.py.job_opening_dashboard.get_data"
}

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["sbw_hrms.utils.before_request"]
# after_request = ["sbw_hrms.utils.after_request"]

# Job Events
# ----------
# before_job = ["sbw_hrms.utils.before_job"]
# after_job = ["sbw_hrms.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"sbw_hrms.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }


fixtures = [
    {"dt": "Property Setter", "filters": [["module", "=", "sbw hrms"]]},
    {"dt": "Client Script", "filters": [["module", "=", "sbw hrms"]]},
    {"dt": "Letter Head"},
    {
        "dt": "Workflow",
        "filters": [["workflow_name", "in", ["Material Transfer Approval"]]]
    },
    {
        "dt": "Workflow Action Master",
    },
    {
        "dt": "Workflow State",
    },
    {"dt": "Terms and Conditions", "filters": [["title", "=", "ANNEXURE - B"]]},
    {
        "dt": "Custom DocPerm",
        "filters": [
            [
                "role",
                "in",
                ["Appointment User", "Appointment Approval", "Front Desk Executive"],
            ]
        ],
    },
    {
        "dt": "Role",
        "filters": [["role_name", "in", ["Appointment User", "Appointment Approval"]]],
    },
      {
        "dt": "Warehouse",
        "filters": [["name", "in", ["Transit - GMCPL","Sales Person Transit  - GMCPL", "Vehicle Transit - GMCPL"]]],
    },
    {"dt": "Web Form", "filters": [["title", "in", ["Candidate`s Information"]]]},
    {"dt": "Workspace", "filters": [["title", "=", "Recruitment"]]},
]
