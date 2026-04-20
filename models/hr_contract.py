from odoo import models, api, _, fields
from odoo.exceptions import UserError
from odoo.tools.float_utils import float_compare

class HrContract(models.Model):
    _inherit = 'hr.contract'

    @api.model_create_multi
    def create(self, vals_list):
        contracts = super().create(vals_list)
        # Optional: create initial wage history for new contracts
        for contract in contracts:
            # create initial record with previous_wage = 0.0
            self.env['payroll.wage.history'].create({
                'employee_id': contract.employee_id.id,
                'contract_id': contract.id,
                'previous_wage': 0.0,
                'current_wage': contract.wage or 0.0,
                'effective_date': fields.Date.context_today(self),
                'responsible_id': self.env.uid,
                '_auto_from_contract': True,
                'revision_no': f"{contract.name or contract.id}-0-"
                               f"{fields.Date.context_today(self).year}",
            })
        return contracts

    def write(self, vals):
        # Only act when wage is updated
        if 'wage' not in vals:
            return super().write(vals)
        # 1. Capture old wages before update
        old_wages = {contract.id: contract.wage or 0.0 for contract in self}
        # 2. Update all records at once
        res = super().write(vals)
        # 3. Process each contract for history creation
        history_vals = []
        for contract in self:
            old_wage = old_wages.get(contract.id, 0.0)
            new_wage = contract.wage or 0.0
            if float_compare(old_wage, new_wage, precision_digits=2) != 0:
                existing_count = self.env['payroll.wage.history'].search_count(
                    [('contract_id', '=', contract.id)])
                year = fields.Date.context_today(self).year
                revision = f"{contract.name or contract.id}-" \
                           f"{existing_count}-{year}"
                history_vals.append({
                    'employee_id': contract.employee_id.id,
                    'contract_id': contract.id,
                    'previous_wage': old_wage,
                    'current_wage': new_wage,
                    'effective_date': fields.Date.context_today(self),
                    'responsible_id': self.env.uid,
                    '_auto_from_contract': True,
                    'revision_no': revision,
                })

        if history_vals:
            self.env['payroll.wage.history'].create(history_vals)

        return res

    def action_salary_adjustment_form(self):
        self.ensure_one()
        histories = self.env['payroll.wage.history'].search(
            [('contract_id', '=', self.id)],
            order="effective_date desc"
        )
        if len(histories) <= 1:
            raise UserError(
                _("This contract has only one wage history. "
                  "No previous adjustment to compare."))

        return self.env.ref(
            'payroll_wage_history.action_salary_adjustment_form_pdf'
        ).report_action(self)
