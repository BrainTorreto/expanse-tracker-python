import unittest
import json
import os
import tempfile
from datetime import datetime
from src.utils import validate_date, validate_amount, get_current_date

class TestExpenseTracker(unittest.TestCase):
    
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(delete=False)
        self.test_data = [
            {"date": "2024-05-01", "category": "Еда", "amount": 500.00, "description": "Обед"},
            {"date": "2024-05-02", "category": "Транспорт", "amount": 300.00, "description": "Такси"},
            {"date": "2024-05-03", "category": "Еда", "amount": 200.00, "description": "Ужин"}
        ]
    
    def tearDown(self):
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_validate_date_valid(self):
        self.assertTrue(validate_date("2024-05-20"))
        self.assertTrue(validate_date("2024-12-31"))
    
    def test_validate_date_invalid(self):
        self.assertFalse(validate_date("2024-13-20"))
        self.assertFalse(validate_date("32.05.2024"))
        self.assertFalse(validate_date("2024-05-32"))
        self.assertFalse(validate_date("invalid"))
    
    def test_validate_amount_positive(self):
        is_valid, amount = validate_amount("100.50")
        self.assertTrue(is_valid)
        self.assertEqual(amount, 100.50)
        
        is_valid, amount = validate_amount("0.01")
        self.assertTrue(is_valid)
        self.assertEqual(amount, 0.01)
    
    def test_validate_amount_negative_or_zero(self):
        is_valid, _ = validate_amount("-100")
        self.assertFalse(is_valid)
        
        is_valid, _ = validate_amount("0")
        self.assertFalse(is_valid)
        
        is_valid, _ = validate_amount("-0.01")
        self.assertFalse(is_valid)
    
    def test_validate_amount_invalid_input(self):
        is_valid, _ = validate_amount("сто рублей")
        self.assertFalse(is_valid)
        
        is_valid, _ = validate_amount("")
        self.assertFalse(is_valid)
        
        is_valid, _ = validate_amount("abc123")
        self.assertFalse(is_valid)
    
    def test_get_current_date_format(self):
        current_date = get_current_date()
        self.assertTrue(validate_date(current_date))
        self.assertEqual(len(current_date), 10)
    
    def test_filter_by_category(self):
        filtered = [e for e in self.test_data if e["category"] == "Еда"]
        self.assertEqual(len(filtered), 2)
        self.assertEqual(filtered[0]["date"], "2024-05-01")
        self.assertEqual(filtered[1]["amount"], 200.00)
    
    def test_filter_by_date_range(self):
        filtered = [e for e in self.test_data if "2024-05-02" <= e["date"] <= "2024-05-03"]
        self.assertEqual(len(filtered), 2)
        self.assertEqual(filtered[0]["category"], "Транспорт")
        self.assertEqual(filtered[1]["category"], "Еда")
    
    def test_filter_by_amount_threshold(self):
        filtered = [e for e in self.test_data if e["amount"] > 250]
        self.assertEqual(len(filtered), 2)
        self.assertEqual(filtered[0]["amount"], 500)
        self.assertEqual(filtered[1]["amount"], 300)
    
    def test_total_sum_calculation(self):
        total = sum(e["amount"] for e in self.test_data)
        self.assertEqual(total, 1000.00)
    
    def test_total_sum_with_filter(self):
        filtered = [e for e in self.test_data if e["category"] == "Еда"]
        total = sum(e["amount"] for e in filtered)
        self.assertEqual(total, 700.00)
    
    def test_expense_structure(self):
        expense = self.test_data[0]
        required_keys = {"date", "category", "amount", "description"}
        self.assertTrue(required_keys.issubset(expense.keys()))
        self.assertIsInstance(expense["amount"], (int, float))
        self.assertIsInstance(expense["date"], str)
        self.assertIsInstance(expense["category"], str)
    
    def test_date_sorting(self):
        unsorted = [
            {"date": "2024-05-03"},
            {"date": "2024-05-01"},
            {"date": "2024-05-02"}
        ]
        sorted_data = sorted(unsorted, key=lambda x: x["date"])
        self.assertEqual(sorted_data[0]["date"], "2024-05-01")
        self.assertEqual(sorted_data[1]["date"], "2024-05-02")
        self.assertEqual(sorted_data[2]["date"], "2024-05-03")

class TestIntegration(unittest.TestCase):
    
    def test_full_workflow(self):
        from src.utils import save_expenses, load_expenses
        
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            filename = tmp.name
        
        amount_str = "1500.00"
        date_str = "2024-05-20"
        
        is_valid_amount, amount = validate_amount(amount_str)
        is_valid_date = validate_date(date_str)
        
        self.assertTrue(is_valid_amount)
        self.assertTrue(is_valid_date)
        
        expense = [{
            "date": date_str,
            "category": "Развлечения",
            "amount": amount,
            "description": "Концерт"
        }]
        
        save_expenses(expense, filename)
        
        loaded = load_expenses(filename)
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0]["amount"], 1500.00)
        self.assertEqual(loaded[0]["description"], "Концерт")
        
        os.unlink(filename)

if __name__ == "__main__":
    unittest.main()