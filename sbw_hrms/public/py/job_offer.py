import frappe
from hrms.hr.doctype.job_offer.job_offer import JobOffer
from frappe.contacts.address_and_contact import (
    delete_contact_and_address,
    load_address_and_contact,
)


class CustomJobOffer(JobOffer):
    def onload(self):
        load_address_and_contact(self)
        super().onload()

    def validate(self):
        # Update salary structure and calculate earnings and deductions
        if self.custom_salary_structure:
            if self.docstatus == 0:
                self.update_salary_structure()
        if self.custom_cost_to_company and self.designation:
            self.update_target_amount()
        return super().validate()


    def update_target_amount(self):
        salary_structure = frappe.get_all("Target Breakdown", filters={"ctc": self.custom_cost_to_company, "enabled": 1, "designation": self.designation}, fields=["name"]) 
        if salary_structure:
            breakdown = frappe.get_doc(
                "Target Breakdown", salary_structure[0].name
            )
            target_amount = 0
            for row in breakdown.itemgroups:
                target_amount += row.target_amount_per_month
            self.custom_target_amount = target_amount
        else:
            frappe.throw("Target breakdown not found for the selected CTC and designation.")

    def update_salary_structure(self):
        salary_structure = frappe.get_doc(
            "Salary Structure", self.custom_salary_structure
        )

        ctc = self.custom_cost_to_company or 0
        base = ctc * (salary_structure.custom_percentage_of_basic / 100) / 12

        total_earnings = 0
        total_deductions = 0
        self.custom_earnings = []
        self.custom_deductions = []
        calculated_values = {
            "BASE": base,
        }

        for row in salary_structure.earnings:
            abbr = row.abbr
            salary_component = row.salary_component
            formula = row.formula

            if formula:
                for key in calculated_values:
                    formula = formula.replace(key, str(calculated_values[key]))

                try:
                    amount = eval(formula)
                except Exception as e:
                    amount = 0

            else:
                amount = row.amount

            self.append(
                "custom_earnings",
                {"salary_component": salary_component, "amount": amount},
            )
            total_earnings += amount

            calculated_values[abbr] = amount

        for row in salary_structure.deductions:
            abbr = row.abbr
            salary_component = row.salary_component
            formula = row.formula

            if formula:
                for key in calculated_values:
                    formula = formula.replace(key, str(calculated_values[key]))

                try:
                    amount = eval(formula)
                except Exception as e:
                    amount = 0
            else:
                amount = row.amount

            self.append(
                "custom_deductions",
                {"salary_component": salary_component, "amount": amount},
            )
            total_deductions += amount
            calculated_values[abbr] = amount

        self.total_earnings = total_earnings
        self.total_deductions = total_deductions

        self.custom_net_pay = total_earnings - total_deductions

        self.custom_amount_in_words = frappe.utils.money_in_words(self.custom_net_pay)
        
