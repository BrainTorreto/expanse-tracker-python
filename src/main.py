import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from .utils import (
    validate_date, validate_amount, get_current_date,
    load_expenses, save_expenses
)

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker - Трекер расходов")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        # Данные
        self.expenses = []
        self.filtered_expenses = []
        self.filename = "expenses.json"
        self.categories = ["Еда", "Транспорт", "Развлечения", "Жильё", 
                          "Здоровье", "Одежда", "Образование", "Другое"]
        
        # Загрузка данных
        self.load_data()
        
        # Создание интерфейса
        self.create_widgets()
        self.update_table()
        self.update_total()
    
    def create_widgets(self):
        # Основной контейнер
        main_container = ttk.Frame(self.root)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # ========== Панель добавления расхода ==========
        input_frame = ttk.LabelFrame(main_container, text="Добавить расход", padding=15)
        input_frame.pack(fill="x", pady=(0, 10))
        
        # Сумма
        ttk.Label(input_frame, text="Сумма (₽):", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w", padx=5)
        self.amount_entry = ttk.Entry(input_frame, width=15, font=("Arial", 10))
        self.amount_entry.grid(row=0, column=1, padx=5)
        self.amount_entry.insert(0, "0.00")
        
        # Категория
        ttk.Label(input_frame, text="Категория:", font=("Arial", 10, "bold")).grid(row=0, column=2, sticky="w", padx=5)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var, 
                                           values=self.categories, width=15, state="readonly")
        self.category_combo.grid(row=0, column=3, padx=5)
        self.category_combo.set("Еда")
        
        # Дата
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):", font=("Arial", 10, "bold")).grid(row=0, column=4, sticky="w", padx=5)
        self.date_entry = ttk.Entry(input_frame, width=12)
        self.date_entry.grid(row=0, column=5, padx=5)
        self.date_entry.insert(0, get_current_date())
        
        # Кнопка добавления
        self.add_btn = ttk.Button(input_frame, text="Добавить расход", command=self.add_expense)
        self.add_btn.grid(row=0, column=6, padx=20)
        
        # Описание
        ttk.Label(input_frame, text="Описание (опционально):", font=("Arial", 9)).grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.desc_entry = ttk.Entry(input_frame, width=50)
        self.desc_entry.grid(row=1, column=1, columnspan=5, sticky="ew", padx=5, pady=5)
        
        # ========== Панель фильтров ==========
        filter_frame = ttk.LabelFrame(main_container, text="Фильтрация", padding=15)
        filter_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(filter_frame, text="Категория:").grid(row=0, column=0, padx=5)
        self.filter_category_var = tk.StringVar()
        self.filter_category_combo = ttk.Combobox(filter_frame, textvariable=self.filter_category_var,
                                                  values=["Все"] + self.categories, width=15, state="readonly")
        self.filter_category_combo.grid(row=0, column=1, padx=5)
        self.filter_category_combo.set("Все")
        
        ttk.Label(filter_frame, text="Дата с (ГГГГ-ММ-ДД):").grid(row=0, column=2, padx=5)
        self.filter_date_start = ttk.Entry(filter_frame, width=12)
        self.filter_date_start.grid(row=0, column=3, padx=5)
        
        ttk.Label(filter_frame, text="по (ГГГГ-ММ-ДД):").grid(row=0, column=4, padx=5)
        self.filter_date_end = ttk.Entry(filter_frame, width=12)
        self.filter_date_end.grid(row=0, column=5, padx=5)
        
        ttk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter).grid(row=0, column=6, padx=5)
        ttk.Button(filter_frame, text="Сбросить", command=self.reset_filter).grid(row=0, column=7, padx=5)
        
        # ========== Панель статистики ==========
        stats_frame = ttk.LabelFrame(main_container, text="Статистика", padding=10)
        stats_frame.pack(fill="x", pady=(0, 10))
        
        self.total_label = ttk.Label(stats_frame, text="Общая сумма за период: 0.00 ₽", 
                                     font=("Arial", 12, "bold"), foreground="green")
        self.total_label.pack(side="left", padx=20)
        
        self.count_label = ttk.Label(stats_frame, text="Количество записей: 0", 
                                     font=("Arial", 10))
        self.count_label.pack(side="left", padx=20)
        
        # ========== Таблица расходов ==========
        table_frame = ttk.LabelFrame(main_container, text="Список расходов", padding=10)
        table_frame.pack(fill="both", expand=True)
        
        tree_frame = ttk.Frame(table_frame)
        tree_frame.pack(fill="both", expand=True)
        
        scrollbar_y = ttk.Scrollbar(tree_frame)
        scrollbar_y.pack(side="right", fill="y")
        
        scrollbar_x = ttk.Scrollbar(tree_frame, orient="horizontal")
        scrollbar_x.pack(side="bottom", fill="x")
        
        columns = ("id", "date", "category", "amount", "description")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                 yscrollcommand=scrollbar_y.set,
                                 xscrollcommand=scrollbar_x.set)
        
        self.tree.heading("id", text="№")
        self.tree.heading("date", text="Дата")
        self.tree.heading("category", text="Категория")
        self.tree.heading("amount", text="Сумма (₽)")
        self.tree.heading("description", text="Описание")
        
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("date", width=100, anchor="center")
        self.tree.column("category", width=120, anchor="center")
        self.tree.column("amount", width=120, anchor="e")
        self.tree.column("description", width=400)
        
        self.tree.pack(fill="both", expand=True)
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
        
        # ========== Нижняя панель ==========
        control_frame = ttk.Frame(main_container)
        control_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Button(control_frame, text="Сохранить в JSON", command=self.save_to_json).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Загрузить из JSON", command=self.load_from_json).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Удалить выбранное", command=self.delete_expense).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Редактировать", command=self.edit_expense).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Расширенная статистика", command=self.show_advanced_stats).pack(side="left", padx=5)
        
        # Статус бар
        self.status_bar = ttk.Label(self.root, text="Готов к работе", relief="sunken")
        self.status_bar.pack(side="bottom", fill="x")
        
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def add_expense(self):
        amount_str = self.amount_entry.get().strip()
        category = self.category_var.get()
        date = self.date_entry.get().strip()
        description = self.desc_entry.get().strip()
        
        is_valid, amount = validate_amount(amount_str)
        if not is_valid:
            messagebox.showerror("Ошибка", "Сумма должна быть положительным числом!")
            return
        
        if not validate_date(date):
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД")
            return
        
        expense = {
            "date": date,
            "category": category,
            "amount": amount,
            "description": description if description else ""
        }
        
        self.expenses.append(expense)
        self.expenses.sort(key=lambda x: x["date"])
        
        self.amount_entry.delete(0, tk.END)
        self.amount_entry.insert(0, "0.00")
        self.desc_entry.delete(0, tk.END)
        self.category_combo.set("Еда")
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, get_current_date())
        
        self.update_table()
        self.update_total()
        self.save_to_json()
        
        self.status_bar.config(text=f"Добавлен расход: {amount} ₽ - {category}")
        messagebox.showinfo("Успех", f"Расход {amount} ₽ добавлен!")
    
    def update_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        display_expenses = self.filtered_expenses if self.filtered_expenses else self.expenses
        
        for idx, expense in enumerate(display_expenses, 1):
            self.tree.insert("", "end", values=(
                idx,
                expense["date"],
                expense["category"],
                f"{expense['amount']:.2f}",
                expense["description"]
            ), tags=('even' if idx % 2 == 0 else 'odd',))
        
        self.tree.tag_configure('odd', background='white')
        self.tree.tag_configure('even', background='#f0f0f0')
        
        self.count_label.config(text=f"Количество записей: {len(display_expenses)}")
    
    def update_total(self):
        display_expenses = self.filtered_expenses if self.filtered_expenses else self.expenses
        total = sum(expense["amount"] for expense in display_expenses)
        self.total_label.config(text=f"Общая сумма за период: {total:.2f} ₽")
        
        if total > 10000:
            self.total_label.config(foreground="red")
        elif total > 5000:
            self.total_label.config(foreground="orange")
        else:
            self.total_label.config(foreground="green")
    
    def apply_filter(self):
        filter_category = self.filter_category_var.get()
        filter_start = self.filter_date_start.get().strip()
        filter_end = self.filter_date_end.get().strip()
        
        self.filtered_expenses = self.expenses.copy()
        
        if filter_category != "Все":
            self.filtered_expenses = [e for e in self.filtered_expenses 
                                     if e["category"] == filter_category]
        
        if filter_start:
            if not validate_date(filter_start):
                messagebox.showerror("Ошибка", "Неверный формат начальной даты!")
                return
            self.filtered_expenses = [e for e in self.filtered_expenses 
                                     if e["date"] >= filter_start]
        
        if filter_end:
            if not validate_date(filter_end):
                messagebox.showerror("Ошибка", "Неверный формат конечной даты!")
                return
            self.filtered_expenses = [e for e in self.filtered_expenses 
                                     if e["date"] <= filter_end]
        
        self.update_table()
        self.update_total()
        self.status_bar.config(text=f"Применён фильтр. Найдено: {len(self.filtered_expenses)}")
    
    def reset_filter(self):
        self.filter_category_var.set("Все")
        self.filter_date_start.delete(0, tk.END)
        self.filter_date_end.delete(0, tk.END)
        self.filtered_expenses = []
        self.update_table()
        self.update_total()
        self.status_bar.config(text="Фильтры сброшены")
    
    def delete_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для удаления!")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранный расход?"):
            item_values = self.tree.item(selected[0])["values"]
            display_expenses = self.filtered_expenses if self.filtered_expenses else self.expenses
            idx = int(item_values[0]) - 1
            
            if self.filtered_expenses:
                expense_to_delete = display_expenses[idx]
                self.expenses.remove(expense_to_delete)
                self.apply_filter()
            else:
                del self.expenses[idx]
                self.update_table()
            
            self.update_total()
            self.save_to_json()
            self.status_bar.config(text="Расход удалён")
            messagebox.showinfo("Успех", "Расход удалён!")
    
    def edit_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись для редактирования!")
            return
        
        item_values = self.tree.item(selected[0])["values"]
        display_expenses = self.filtered_expenses if self.filtered_expenses else self.expenses
        idx = int(item_values[0]) - 1
        expense = display_expenses[idx]
        
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Редактирование расхода")
        edit_window.geometry("400x300")
        edit_window.resizable(False, False)
        
        ttk.Label(edit_window, text="Сумма (₽):", font=("Arial", 10, "bold")).pack(pady=5)
        amount_var = tk.StringVar(value=str(expense["amount"]))
        amount_entry = ttk.Entry(edit_window, textvariable=amount_var, width=20)
        amount_entry.pack(pady=5)
        
        ttk.Label(edit_window, text="Категория:", font=("Arial", 10, "bold")).pack(pady=5)
        category_var = tk.StringVar(value=expense["category"])
        category_combo = ttk.Combobox(edit_window, textvariable=category_var, 
                                      values=self.categories, width=20, state="readonly")
        category_combo.pack(pady=5)
        
        ttk.Label(edit_window, text="Дата (ГГГГ-ММ-ДД):", font=("Arial", 10, "bold")).pack(pady=5)
        date_var = tk.StringVar(value=expense["date"])
        date_entry = ttk.Entry(edit_window, textvariable=date_var, width=20)
        date_entry.pack(pady=5)
        
        ttk.Label(edit_window, text="Описание:", font=("Arial", 10, "bold")).pack(pady=5)
        desc_var = tk.StringVar(value=expense["description"])
        desc_entry = ttk.Entry(edit_window, textvariable=desc_var, width=40)
        desc_entry.pack(pady=5)
        
        def save_changes():
            is_valid, new_amount = validate_amount(amount_var.get())
            if not is_valid:
                messagebox.showerror("Ошибка", "Неверная сумма!")
                return
            
            if not validate_date(date_var.get()):
                messagebox.showerror("Ошибка", "Неверная дата!")
                return
            
            expense["amount"] = new_amount
            expense["category"] = category_var.get()
            expense["date"] = date_var.get()
            expense["description"] = desc_var.get()
            
            self.expenses.sort(key=lambda x: x["date"])
            self.update_table()
            self.update_total()
            self.save_to_json()
            
            edit_window.destroy()
            self.status_bar.config(text="Расход отредактирован")
            messagebox.showinfo("Успех", "Изменения сохранены!")
        
        ttk.Button(edit_window, text="Сохранить", command=save_changes).pack(pady=20)
    
    def show_advanced_stats(self):
        display_expenses = self.filtered_expenses if self.filtered_expenses else self.expenses
        
        if not display_expenses:
            messagebox.showinfo("Статистика", "Нет данных для анализа")
            return
        
        stats_by_category = {}
        for expense in display_expenses:
            cat = expense["category"]
            amount = expense["amount"]
            stats_by_category[cat] = stats_by_category.get(cat, 0) + amount
        
        total = sum(expense["amount"] for expense in display_expenses)
        average = total / len(display_expenses) if display_expenses else 0
        max_expense = max(display_expenses, key=lambda x: x["amount"]) if display_expenses else None
        min_expense = min(display_expenses, key=lambda x: x["amount"]) if display_expenses else None
        
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Расширенная статистика")
        stats_window.geometry("600x500")
        
        text_widget = tk.Text(stats_window, wrap="word", font=("Courier", 10))
        text_widget.pack(fill="both", expand=True, padx=10, pady=10)
        
        stats_text = f"""
============================================================
        РАСШИРЕННАЯ СТАТИСТИКА РАСХОДОВ
============================================================

ОБЩАЯ ИНФОРМАЦИЯ:
- Всего записей: {len(display_expenses)}
- Общая сумма: {total:.2f} ₽
- Средний расход: {average:.2f} ₽
- Максимальный расход: {max_expense['amount']:.2f} ₽ ({max_expense['category']}, {max_expense['date']})
- Минимальный расход: {min_expense['amount']:.2f} ₽ ({min_expense['category']}, {min_expense['date']})

РАСПРЕДЕЛЕНИЕ ПО КАТЕГОРИЯМ:
"""
        for category, amount in sorted(stats_by_category.items(), key=lambda x: x[1], reverse=True):
            percent = (amount / total) * 100 if total > 0 else 0
            stats_text += f"- {category:<12} {amount:>10.2f} ₽  ({percent:>5.1f}%)\n"
        
        stats_text += f"""
============================================================
СОВЕТ: Самые большие траты в категории "{max(stats_by_category, key=stats_by_category.get)}"
"""
        
        text_widget.insert("1.0", stats_text)
        text_widget.config(state="disabled")
        
        ttk.Button(stats_window, text="Закрыть", command=stats_window.destroy).pack(pady=10)
    
    def save_to_json(self):
        if save_expenses(self.expenses, self.filename):
            self.status_bar.config(text=f"Данные сохранены в {self.filename}")
    
    def load_from_json(self):
        expenses = load_expenses(self.filename)
        if expenses:
            self.expenses = expenses
            self.expenses.sort(key=lambda x: x["date"])
            self.reset_filter()
            self.status_bar.config(text=f"Загружено {len(self.expenses)} записей")
            messagebox.showinfo("Успех", f"Загружено {len(self.expenses)} записей!")
        else:
            messagebox.showwarning("Внимание", f"Файл {self.filename} не найден или пуст!")
    
    def load_data(self):
        self.expenses = load_expenses(self.filename)
        self.expenses.sort(key=lambda x: x["date"])
    
    def on_select(self, event):
        selected = self.tree.selection()
        if selected:
            self.status_bar.config(text="Запись выбрана")
    
    def on_closing(self):
        self.save_to_json()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()

if __name__ == "__main__":
    main()