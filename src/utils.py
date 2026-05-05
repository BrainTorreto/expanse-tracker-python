from datetime import datetime
import json
import os

def validate_date(date_str):
    """Проверка формата даты ГГГГ-ММ-ДД"""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def validate_amount(amount_str):
    """Проверка суммы (положительное число)"""
    try:
        amount = float(amount_str)
        return amount > 0, amount
    except ValueError:
        return False, 0

def get_current_date():
    """Возвращает текущую дату в формате ГГГГ-ММ-ДД"""
    return datetime.now().strftime("%Y-%m-%d")

def load_expenses(filename="expenses.json"):
    """Загрузка расходов из JSON"""
    if os.path.exists(filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def save_expenses(expenses, filename="expenses.json"):
    """Сохранение расходов в JSON"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(expenses, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Ошибка сохранения: {e}")
        return False