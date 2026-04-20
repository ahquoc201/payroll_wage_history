# -*- coding: utf-8 -*-
{
    "name": "Payroll Wage History",
    "version": "16.0.0.1.0",
    "summary": "Track history of payroll wage changes for contracts",
    "category": "Generic Model/Human Resources",
    "author": "ahq <quoanh101@gmail.com>",
    "license": "LGPL-3",
    "depends": ["base", "hr", "hr_contract", "report_xlsx"],
    "data": [
        "security/payroll_wage_history_security.xml",
        "security/ir.model.access.csv",
        "reports/salary_adjustment_form_templates.xml",
        "reports/report.xml",
        "views/wage_history_report_wizard_views.xml",  
        "views/payroll_wage_history_views.xml",         
        "views/hr_contract_view.xml",
    ],
    "installable": True,
    "application": True,
}
