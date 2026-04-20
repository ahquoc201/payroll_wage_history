from odoo.tests.common import TransactionCase
from odoo.exceptions import UserError
from odoo import fields


class TestWageHistory(TransactionCase):

    def setUp(self):
        super(TestWageHistory, self).setUp()
        # Create an employee
        self.employee = self.env['hr.employee'].create({
            'name': 'Test Employee',
        })
        # Create a contract
        # This will trigger the create() override in hr.contract
        self.contract = self.env['hr.contract'].create({
            'name': 'Test Contract',
            'employee_id': self.employee.id,
            'wage': 1000.0,
            'date_start': fields.Date.today(),
        })

    def test_01_initial_history_creation(self):
        """Test that revision 0 is created when contract is created."""
        histories = self.env['payroll.wage.history'].search([
            ('contract_id', '=', self.contract.id)
        ])
        self.assertEqual(
            len(histories), 1, "Should have 1 history record initially")
        self.assertEqual(histories.current_wage, 1000.0)
        self.assertEqual(histories.previous_wage, 0.0)
        self.assertIn(
            '-0-', histories.revision_no,
            "Revision number should indicate version 0")

    def test_02_wage_update_history_creation(self):
        """Test that a new history record is created when wage is updated."""
        # This will trigger the write() override in hr.contract
        self.contract.write({'wage': 1500.0})

        histories = self.env['payroll.wage.history'].search([
            ('contract_id', '=', self.contract.id)
        ], order='id desc')

        self.assertEqual(
            len(histories), 2, "Should have 2 history records after update")

        latest = histories[0]
        self.assertEqual(latest.previous_wage, 1000.0)
        self.assertEqual(latest.current_wage, 1500.0)
        self.assertEqual(latest.difference, 500.0)
        self.assertEqual(latest.percentage, 50.0)
        self.assertIn(
            '-1-', latest.revision_no,
            "Revision number should indicate version 1")

    def test_03_manual_creation_restriction(self):
        """Test that manual creation of history records is blocked."""
        with self.assertRaises(UserError):
            self.env['payroll.wage.history'].create({
                'employee_id': self.employee.id,
                'contract_id': self.contract.id,
                'current_wage': 2000.0,
                'effective_date': fields.Date.today(),
            })

    def test_04_employee_count_compute(self):
        """Test that wage_history_rec_count on employee is updated
        correctly."""
        # Initial count (Revision 0)
        self.employee._compute_wage_history_rec_count()
        self.assertEqual(self.employee.wage_history_rec_count, 1)

        # After update (Revision 1)
        self.contract.write({'wage': 1200.0})
        self.employee._compute_wage_history_rec_count()
        self.assertEqual(self.employee.wage_history_rec_count, 2)
