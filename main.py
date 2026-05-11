from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from expense_logic import Expense, filter_expenses, load_expenses, make_expense, save_expenses, total_amount


DATA_FILE = Path("expenses.json")


class ExpenseTrackerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Expense Tracker")
        self.geometry("920x620")
        self.minsize(780, 520)

        self.expenses: list[Expense] = []
        self.visible_expenses: list[Expense] = []

        self.amount_var = tk.StringVar()
        self.category_var = tk.StringVar()
        self.date_var = tk.StringVar()
        self.note_var = tk.StringVar()
        self.filter_category_var = tk.StringVar()
        self.filter_start_var = tk.StringVar()
        self.filter_end_var = tk.StringVar()
        self.total_var = tk.StringVar(value="Итого: 0.00")
        self.status_var = tk.StringVar(value="Готово")

        self._build_ui()
        self._load_default_data()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        form = ttk.LabelFrame(self, text="Новый расход", padding=12)
        form.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        for index in range(8):
            form.columnconfigure(index, weight=1)

        ttk.Label(form, text="Сумма").grid(row=0, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.amount_var, width=14).grid(row=1, column=0, sticky="ew", padx=(0, 8))

        ttk.Label(form, text="Категория").grid(row=0, column=1, sticky="w")
        ttk.Entry(form, textvariable=self.category_var, width=18).grid(row=1, column=1, sticky="ew", padx=(0, 8))

        ttk.Label(form, text="Дата").grid(row=0, column=2, sticky="w")
        ttk.Entry(form, textvariable=self.date_var, width=14).grid(row=1, column=2, sticky="ew", padx=(0, 8))

        ttk.Label(form, text="Комментарий").grid(row=0, column=3, sticky="w")
        ttk.Entry(form, textvariable=self.note_var).grid(row=1, column=3, columnspan=3, sticky="ew", padx=(0, 8))

        ttk.Button(form, text="Добавить расход", command=self.add_expense).grid(row=1, column=6, sticky="ew", padx=(0, 8))
        ttk.Button(form, text="Очистить", command=self.clear_form).grid(row=1, column=7, sticky="ew")

        table_frame = ttk.Frame(self, padding=(12, 6))
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        columns = ("amount", "category", "date", "note")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        self.table.heading("amount", text="Сумма")
        self.table.heading("category", text="Категория")
        self.table.heading("date", text="Дата")
        self.table.heading("note", text="Комментарий")
        self.table.column("amount", width=120, anchor="e")
        self.table.column("category", width=180)
        self.table.column("date", width=120, anchor="center")
        self.table.column("note", width=360)
        self.table.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)

        filter_frame = ttk.LabelFrame(self, text="Фильтр и файлы", padding=12)
        filter_frame.grid(row=2, column=0, sticky="ew", padx=12, pady=(6, 12))
        for index in range(9):
            filter_frame.columnconfigure(index, weight=1)

        ttk.Label(filter_frame, text="Категория").grid(row=0, column=0, sticky="w")
        ttk.Entry(filter_frame, textvariable=self.filter_category_var).grid(row=1, column=0, sticky="ew", padx=(0, 8))

        ttk.Label(filter_frame, text="С даты").grid(row=0, column=1, sticky="w")
        ttk.Entry(filter_frame, textvariable=self.filter_start_var).grid(row=1, column=1, sticky="ew", padx=(0, 8))

        ttk.Label(filter_frame, text="По дату").grid(row=0, column=2, sticky="w")
        ttk.Entry(filter_frame, textvariable=self.filter_end_var).grid(row=1, column=2, sticky="ew", padx=(0, 8))

        ttk.Button(filter_frame, text="Применить", command=self.apply_filter).grid(row=1, column=3, sticky="ew", padx=(0, 8))
        ttk.Button(filter_frame, text="Сбросить", command=self.reset_filter).grid(row=1, column=4, sticky="ew", padx=(0, 8))
        ttk.Button(filter_frame, text="Загрузить JSON", command=self.load_from_dialog).grid(row=1, column=5, sticky="ew", padx=(0, 8))
        ttk.Button(filter_frame, text="Сохранить JSON", command=self.save_to_dialog).grid(row=1, column=6, sticky="ew", padx=(0, 8))
        ttk.Label(filter_frame, textvariable=self.total_var, font=("Segoe UI", 10, "bold")).grid(row=1, column=7, sticky="e", padx=(0, 8))
        ttk.Label(filter_frame, textvariable=self.status_var).grid(row=1, column=8, sticky="e")

    def _load_default_data(self) -> None:
        try:
            self.expenses = load_expenses(DATA_FILE)
        except (ValueError, OSError) as error:
            messagebox.showwarning("Загрузка JSON", str(error))
            self.expenses = []
        self.reset_filter()

    def add_expense(self) -> None:
        try:
            expense = make_expense(
                self.amount_var.get(),
                self.category_var.get(),
                self.date_var.get(),
                self.note_var.get(),
            )
        except ValueError as error:
            messagebox.showerror("Ошибка ввода", str(error))
            return

        self.expenses.append(expense)
        self.clear_form()
        self.reset_filter()
        self.save_default_data()
        self.status_var.set("Расход добавлен")

    def clear_form(self) -> None:
        self.amount_var.set("")
        self.category_var.set("")
        self.date_var.set("")
        self.note_var.set("")

    def apply_filter(self) -> None:
        try:
            self.visible_expenses = filter_expenses(
                self.expenses,
                self.filter_category_var.get(),
                self.filter_start_var.get(),
                self.filter_end_var.get(),
            )
        except ValueError as error:
            messagebox.showerror("Ошибка фильтра", str(error))
            return
        self.refresh_table()
        self.status_var.set("Фильтр применен")

    def reset_filter(self) -> None:
        self.filter_category_var.set("")
        self.filter_start_var.set("")
        self.filter_end_var.set("")
        self.visible_expenses = list(self.expenses)
        self.refresh_table()
        self.status_var.set("Фильтр сброшен")

    def refresh_table(self) -> None:
        self.table.delete(*self.table.get_children())
        for expense in self.visible_expenses:
            self.table.insert(
                "",
                tk.END,
                values=(f"{expense.amount:.2f}", expense.category, expense.date, expense.note),
            )
        self.total_var.set(f"Итого: {total_amount(self.visible_expenses):.2f}")

    def save_default_data(self) -> None:
        try:
            save_expenses(DATA_FILE, self.expenses)
        except OSError as error:
            messagebox.showerror("Сохранение JSON", str(error))

    def load_from_dialog(self) -> None:
        filename = filedialog.askopenfilename(
            title="Выберите JSON-файл",
            filetypes=(("JSON files", "*.json"), ("All files", "*.*")),
        )
        if not filename:
            return

        try:
            self.expenses = load_expenses(Path(filename))
        except (ValueError, OSError) as error:
            messagebox.showerror("Загрузка JSON", str(error))
            return
        self.reset_filter()
        self.status_var.set(f"Загружено: {Path(filename).name}")

    def save_to_dialog(self) -> None:
        filename = filedialog.asksaveasfilename(
            title="Сохранить JSON",
            defaultextension=".json",
            filetypes=(("JSON files", "*.json"), ("All files", "*.*")),
        )
        if not filename:
            return

        try:
            save_expenses(Path(filename), self.expenses)
        except OSError as error:
            messagebox.showerror("Сохранение JSON", str(error))
            return
        self.status_var.set(f"Сохранено: {Path(filename).name}")


if __name__ == "__main__":
    app = ExpenseTrackerApp()
    app.mainloop()
