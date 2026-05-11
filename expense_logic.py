from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path


DATE_FORMAT = "%Y-%m-%d"


@dataclass(frozen=True)
class Expense:
    amount: float
    category: str
    date: str
    note: str = ""


def parse_amount(value: str) -> float:
    normalized = value.strip().replace(",", ".")
    try:
        amount = float(normalized)
    except ValueError as exc:
        raise ValueError("Сумма должна быть числом.") from exc

    if amount <= 0:
        raise ValueError("Сумма должна быть положительным числом.")
    return round(amount, 2)


def parse_date(value: str) -> str:
    try:
        parsed = datetime.strptime(value.strip(), DATE_FORMAT).date()
    except ValueError as exc:
        raise ValueError("Дата должна быть в формате ГГГГ-ММ-ДД.") from exc
    return parsed.isoformat()


def make_expense(amount: str, category: str, expense_date: str, note: str = "") -> Expense:
    clean_category = category.strip()
    if not clean_category:
        raise ValueError("Категория не должна быть пустой.")

    return Expense(
        amount=parse_amount(amount),
        category=clean_category,
        date=parse_date(expense_date),
        note=note.strip(),
    )


def filter_expenses(
    expenses: list[Expense],
    category: str = "",
    start_date: str = "",
    end_date: str = "",
) -> list[Expense]:
    category_query = category.strip().lower()
    start = date.min if not start_date.strip() else datetime.strptime(parse_date(start_date), DATE_FORMAT).date()
    end = date.max if not end_date.strip() else datetime.strptime(parse_date(end_date), DATE_FORMAT).date()

    if start > end:
        raise ValueError("Начальная дата не может быть позже конечной.")

    result: list[Expense] = []
    for expense in expenses:
        current = datetime.strptime(expense.date, DATE_FORMAT).date()
        category_matches = not category_query or category_query in expense.category.lower()
        date_matches = start <= current <= end
        if category_matches and date_matches:
            result.append(expense)
    return result


def total_amount(expenses: list[Expense]) -> float:
    return round(sum(expense.amount for expense in expenses), 2)


def load_expenses(path: Path) -> list[Expense]:
    if not path.exists():
        return []

    with path.open("r", encoding="utf-8") as file:
        raw_data = json.load(file)

    if not isinstance(raw_data, list):
        raise ValueError("JSON-файл должен содержать список расходов.")

    expenses: list[Expense] = []
    for item in raw_data:
        expenses.append(
            make_expense(
                str(item.get("amount", "")),
                str(item.get("category", "")),
                str(item.get("date", "")),
                str(item.get("note", "")),
            )
        )
    return expenses


def save_expenses(path: Path, expenses: list[Expense]) -> None:
    with path.open("w", encoding="utf-8") as file:
        json.dump([asdict(expense) for expense in expenses], file, ensure_ascii=False, indent=2)
