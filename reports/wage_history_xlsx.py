from odoo import models
from datetime import date

class WageHistoryXlsx(models.AbstractModel):
    _name = 'report.payroll_wage_history.report_wage_history_xlsx'
    _inherit = 'report.report_xlsx.abstract'

    def generate_xlsx_report(self, workbook, data, records):
        sheet = workbook.add_worksheet('Wage History')
        bold = workbook.add_format({'bold': True})

        headers = ['Employee', 'Current Wage', 'Previous Wage', 'Raise (%)', 'Effective Months']
        for col, header in enumerate(headers):
            sheet.write(0, col, header, bold)

        row = 1
        today = date.today()
        for rec in records.filtered(lambda r: r.employee_id.active):
            months = (today.year - rec.effective_date.year) * 12 + (today.month - rec.effective_date.month)
            sheet.write(row, 0, rec.employee_id.name)
            sheet.write(row, 1, rec.current_wage)
            sheet.write(row, 2, rec.previous_wage)
            sheet.write(row, 3, rec.percentage)
            sheet.write(row, 4, months)
            row += 1
