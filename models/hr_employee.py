# payroll_wage_history/models/hr_employee.py
from odoo import models, fields, api


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    wage_history_ids = fields.One2many(
        'payroll.wage.history',
        'employee_id',
        string='Wage History Records'
    )
    wage_history_rec_count = fields.Integer(
        string='Wage History Record(s)',
        compute='_compute_wage_history_rec_count',
        store=True,
        readonly=True,
    )

    @api.depends('wage_history_ids')
    def _compute_wage_history_rec_count(self):
        # Set default to 0
        for employee in self:
            employee.wage_history_rec_count = 0

        if not self.ids:
            return
        # Perform a single database query to count all histories for all
        # emps in self
        wage_data = self.env['payroll.wage.history'].read_group(
            domain=[('employee_id', 'in', self.ids)],
            fields=['employee_id'],
            groupby=['employee_id']
        )

        mapped_data = {
            data['employee_id'][0]: data['employee_id_count']
            for data in wage_data
        }

        for employee in self:
            employee.wage_history_rec_count = mapped_data.get(employee.id, 0)
