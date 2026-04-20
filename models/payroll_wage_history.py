# payroll_wage_history/models/payroll_wage_history.py
from odoo import models, fields, api
from odoo.exceptions import UserError


class PayrollWageHistory(models.Model):
    _name = 'payroll.wage.history'
    _description = 'Payroll Wage History'
    _rec_name = 'revision_no'
    _order = 'effective_date desc, id desc'

    revision_no = fields.Char(
        string='Revision No.',
        readonly=True,
        index=True
    )
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True,
        ondelete='restrict',
        index=True,
        readonly=True
    )
    contract_id = fields.Many2one(
        'hr.contract',
        string='Contract',
        required=True,
        ondelete='cascade',
        index=True,
        readonly=True
    )
    department_id = fields.Many2one(
        'hr.department',
        related='contract_id.employee_id.department_id',
        string='Department',
        store=True,
        readonly=True
    )
    job_id = fields.Many2one(
        'hr.job',
        related='contract_id.employee_id.job_id',
        string='Job Title',
        store=True,
        readonly=True
    )

    previous_wage = fields.Float(
        string='Previous payroll wage',
        digits=(16, 2),
        readonly=True
    )
    current_wage = fields.Float(
        string='Current payroll wage',
        digits=(16, 2),
        readonly=True
    )
    difference = fields.Float(
        string='Difference',
        digits=(16, 2),
        compute='_compute_difference',
        store=True,
        readonly=True
    )
    percentage = fields.Float(
        string='Percentage (%)',
        digits=(5, 2),
        compute='_compute_difference',
        store=True,
        readonly=True
    )

    effective_date = fields.Date(
        string='Effective date',
        readonly=True,
        index=True
    )
    responsible_id = fields.Many2one(
        'res.users',
        string='Responsible',
        readonly=True
    )

    _sql_constraints = [
        (
            'revision_unique_per_contract',
            'unique(contract_id, revision_no)',
            'Revision No must be unique per contract.'
        )
    ]

    @api.depends('previous_wage', 'current_wage')
    def _compute_difference(self):
        for record in self:
            prev = record.previous_wage or 0.0
            curr = record.current_wage or 0.0
            record.difference = curr - prev
            record.percentage = (
                record.difference / prev * 100.0) if prev else 0.0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # Pop the flag to avoid "unknown field" errors, default to False
            is_auto_created = vals.pop('_auto_from_contract', False)

            if not is_auto_created:
                raise UserError(
                    'Wage history records cannot be created manually. '
                    'They are automatically generated when a contract is '
                    'updated.')

        return super().create(vals_list)

    def write(self, vals):
        raise UserError('Wage history records cannot be edited.')

    def unlink(self):
        raise UserError('Wage history records cannot be deleted.')
