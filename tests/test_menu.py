# payroll_wage_history/tests/test_menu.py
from odoo.tests.common import TransactionCase


class TestPayrollWageHistoryMenu(TransactionCase):

    def test_menu_and_action_exist(self):
        menu = self.env.ref(
            'payroll_wage_history.menu_payroll_wage_history_root',
            raise_if_not_found=False)

        self.assertTrue(menu, "Menu 'Wage History' should exist")

        action = self.env.ref(
            'payroll_wage_history.action_payroll_wage_history',
            raise_if_not_found=False)
        self.assertTrue(action, "Action for Wage History should exist")
        self.assertEqual(
            action.res_model, 'payroll.wage.history',
            "Action must open payroll.wage.history")
