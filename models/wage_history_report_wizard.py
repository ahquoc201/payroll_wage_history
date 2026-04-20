from odoo import models, fields


class WageHistoryReportWizard(models.TransientModel):
    _name = 'wage.history.report.wizard'
    _description = 'Wage History Report Wizard'

    # Ví dụ thêm tùy chọn filter bổ sung
    employee_id = fields.Many2one('hr.employee', string='Employee')
    department_id = fields.Many2one('hr.department', string='Department')

    def action_print_report(self):
        records = self.env['payroll.wage.history'].search(
            self.env.context.get('domain', []))
        return self.env.ref(
            'payroll_wage_history.action_wage_history_xlsx'
        ).report_action(records)
