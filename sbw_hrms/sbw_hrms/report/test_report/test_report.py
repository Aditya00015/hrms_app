# Copyright (c) 2025, sanskar technolab and contributors
# For license information, please see license.txt

import frappe
import json

def execute(filters=None):
    filters = filters or {}
    

    # Parse territories from hidden filter
    territory_list = []
    if filters.get("territories_json"):
        try:
            territory_list = json.loads(filters["territories_json"])
        except Exception as e:
            frappe.log_error(f"Error parsing territories_json: {str(e)}")

    columns = [
        {"label": "Territory Name", "fieldname": "territory_name", "fieldtype": "Data", "width": 200},
        {"label": "Territory Manager", "fieldname": "territory_manager", "fieldtype": "Data", "width": 200},
        {"label": "Parent Territory Type", "fieldname": "custom_parent_territory_type", "fieldtype": "Data", "width": 180},
        {"label": "Territory Type", "fieldname": "custom_territory_type", "fieldtype": "Data", "width": 150},
        {"label": "Unique Code", "fieldname": "custom_unique_code", "fieldtype": "Data", "width": 120},
    ]

    conditions = {}
    if territory_list:
        last_territory = territory_list[-1]  # get last value
        conditions["territory_name"] = last_territory

    data = frappe.get_all(
        "Territory",
        filters=conditions,
        fields=[
            "territory_name",
            "territory_manager",
            "custom_parent_territory_type",
            "custom_territory_type",
            "custom_unique_code",
        ],
        order_by="territory_name asc"
    )

    return columns, data
