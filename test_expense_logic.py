import json
import tempfile
import unittest
from pathlib import Path

from expense_logic import Expense, filter_expenses, load_expenses, make_expense, save_expenses, total_amount


class ExpenseLogicTest(unittest.TestCase):
    def test_make_expense_accepts_valid_input(self):
        expense = make_expense("250.50", "Еда", "2026-05-11", "обед")

        self.assertEqual(expense.amount, 250.50)
        self.assertEqual(expense.category, "Еда")
        self.assertEqual(expense.date, "2026-05-11")
        self.assertEqual(expense.note, "обед")

    def test_make_expense_rejects_negative_amount(self):
        with self.assertRaises(ValueError):
            make_expense("-10", "Транспорт", "2026-05-11")

    def test_make_expense_rejects_wrong_date(self):
        with self.assertRaises(ValueError):
            make_expense("10", "Транспорт", "11.05.2026")

    def test_filter_by_category_and_date_period(self):
        expenses = [
            Expense(100, "Еда", "2026-05-01"),
            Expense(50, "Транспорт", "2026-05-05"),
            Expense(250, "Еда", "2026-06-01"),
        ]

        filtered = filter_expenses(expenses, category="еда", start_date="2026-05-01", end_date="2026-05-31")

        self.assertEqual(filtered, [expenses[0]])
        self.assertEqual(total_amount(filtered), 100)

    def test_filter_rejects_wrong_period(self):
        with self.assertRaises(ValueError):
            filter_expenses([], start_date="2026-06-01", end_date="2026-05-01")

    def test_save_and_load_json(self):
        expenses = [Expense(77.7, "Развлечения", "2026-05-11", "кино")]

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "expenses.json"
            save_expenses(path, expenses)
            loaded = load_expenses(path)

        self.assertEqual(loaded, expenses)

    def test_load_json_rejects_not_list(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text(json.dumps({"amount": 100}), encoding="utf-8")

            with self.assertRaises(ValueError):
                load_expenses(path)


if __name__ == "__main__":
    unittest.main()
