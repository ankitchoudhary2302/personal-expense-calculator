import csv
from datetime import datetime
from pathlib import Path

EXPENSES_FILE = Path("expenses.csv")
BUDGET_FILE = Path("budget.txt")
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Other"]


def load_budget() -> float | None:
    if not BUDGET_FILE.exists():
        return None
    try:
        value = float(BUDGET_FILE.read_text(encoding="utf-8").strip())
        return value if value >= 0 else None
    except ValueError:
        return None


def save_budget(budget: float) -> None:
    BUDGET_FILE.write_text(f"{budget:.2f}", encoding="utf-8")


def load_expenses() -> list[dict]:
    if not EXPENSES_FILE.exists():
        return []
    records = []
    with EXPENSES_FILE.open(mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                amount = float(row["amount"])
                if amount < 0:
                    continue
                records.append({
                    "date": row["date"].strip(),
                    "category": row["category"].strip() or "Other",
                    "amount": amount,
                    "note": row.get("note", "").strip(),
                })
            except (KeyError, ValueError):
                continue
    return records


def save_expenses(expenses: list[dict]) -> None:
    with EXPENSES_FILE.open(mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["date", "category", "amount", "note"])
        writer.writeheader()
        for exp in expenses:
            writer.writerow({
                "date": exp["date"],
                "category": exp["category"],
                "amount": f"{exp['amount']:.2f}",
                "note": exp["note"],
            })


def prompt_date(default: str | None = None) -> str:
    today_str = datetime.now().strftime("%Y-%m-%d")
    while True:
        hint = f" [{default}]" if default else f" [default: {today_str}]"
        raw = input(f"Enter date (YYYY-MM-DD){hint}: ").strip()
        if not raw:
            if default:
                return default
            return today_str
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD (e.g., 2026-11-29).")


def prompt_amount(default: float | None = None) -> float:
    while True:
        hint = f" [{default:.2f}]" if default is not None else ""
        raw = input(f"Enter amount (₹){hint}: ").strip()
        if not raw and default is not None:
            return default
        try:
            val = float(raw)
            if val <= 0:
                print("Amount must be greater than zero.")
                continue
            return round(val, 2)
        except ValueError:
            print("Invalid amount. Please enter a numeric value.")


def prompt_category(default: str | None = None) -> str:
    print("Categories:", ", ".join(f"{i+1}. {c}" for i, c in enumerate(CATEGORIES)))
    while True:
        hint = f" [{default}]" if default else ""
        raw = input(f"Choose category number or name{hint}: ").strip()
        if not raw and default:
            return default
        if raw.isdigit():
            idx = int(raw) - 1
            if 0 <= idx < len(CATEGORIES):
                return CATEGORIES[idx]
        for cat in CATEGORIES:
            if raw.lower() == cat.lower():
                return cat
        print("Invalid category. Pick a listed number or category name.")


def prompt_note(default: str | None = None) -> str:
    hint = f" [{default}]" if default else ""
    raw = input(f"Enter note / description (optional){hint}: ").strip()
    if not raw and default is not None:
        return default
    return raw


def set_budget_flow() -> float:
    current = load_budget()
    while True:
        hint = f" (current: ₹{current:,.2f})" if current is not None else ""
        raw = input(f"Set budget amount (₹){hint}: ").strip()
        try:
            budget = float(raw)
            if budget < 0:
                print("Budget cannot be negative.")
                continue
            save_budget(round(budget, 2))
            print(f"Budget saved: ₹{budget:,.2f}")
            return round(budget, 2)
        except ValueError:
            print("Please enter a valid number.")


def add_expense(expenses: list[dict]) -> None:
    print("\n--- Add Expense ---")
    date_str = prompt_date()
    category = prompt_category()
    amount = prompt_amount()
    note = prompt_note()

    expenses.append({
        "date": date_str,
        "category": category,
        "amount": amount,
        "note": note,
    })
    save_expenses(expenses)
    print(f"Added ₹{amount:,.2f} under {category} on {date_str}.")


def list_expenses(expenses: list[dict]) -> None:
    if not expenses:
        print("\nNo expenses recorded yet.")
        return
    print("\n--- Recorded Expenses ---")
    print(f"{'#':<4} {'Date':<12} {'Category':<12} {'Amount (₹)':>12}  Note")
    print("-" * 65)
    for idx, exp in enumerate(expenses, start=1):
        print(f"{idx:<4} {exp['date']:<12} {exp['category']:<12} {exp['amount']:>12,.2f}  {exp['note']}")


def edit_expense(expenses: list[dict]) -> None:
    if not expenses:
        print("\nNo expenses to edit.")
        return
    list_expenses(expenses)
    raw = input("\nEnter expense # to edit (or press Enter to cancel): ").strip()
    if not raw:
        return
    if not raw.isdigit() or not (1 <= int(raw) <= len(expenses)):
        print("Invalid selection.")
        return

    item = expenses[int(raw) - 1]
    print("Press Enter to keep the existing value in brackets.")
    item["date"] = prompt_date(default=item["date"])
    item["category"] = prompt_category(default=item["category"])
    item["amount"] = prompt_amount(default=item["amount"])
    item["note"] = prompt_note(default=item["note"])

    save_expenses(expenses)
    print("Expense updated.")


def delete_expense(expenses: list[dict]) -> None:
    if not expenses:
        print("\nNo expenses to delete.")
        return
    list_expenses(expenses)
    raw = input("\nEnter expense # to delete (or press Enter to cancel): ").strip()
    if not raw:
        return
    if not raw.isdigit() or not (1 <= int(raw) <= len(expenses)):
        print("Invalid selection.")
        return

    removed = expenses.pop(int(raw) - 1)
    save_expenses(expenses)
    print(f"Deleted ₹{removed['amount']:,.2f} ({removed['category']} on {removed['date']}).")


def show_summary(expenses: list[dict], budget: float | None) -> None:
    total_spent = round(sum(e["amount"] for e in expenses), 2)
    category_totals = {cat: 0.0 for cat in CATEGORIES}
    for exp in expenses:
        cat = exp["category"] if exp["category"] in category_totals else "Other"
        category_totals[cat] = round(category_totals[cat] + exp["amount"], 2)

    print("\n================ EXPENSE SUMMARY ================")
    print(f"Total Entries   : {len(expenses)}")
    print(f"Total Expenses  : ₹{total_spent:,.2f}")

    if budget is not None:
        remaining = round(budget - total_spent, 2)
        print(f"Set Budget      : ₹{budget:,.2f}")
        print(f"Remaining Budget: ₹{remaining:,.2f}")
        if total_spent > budget:
            print(f"Status          : OVER BUDGET by ₹{abs(remaining):,.2f}!")
        elif budget > 0 and total_spent >= 0.8 * budget:
            print("Status          : WARNING — Used 80% or more of budget.")
        else:
            print("Status          : Within budget.")
    else:
        print("Set Budget      : Not set yet")

    print("\n--- Category Breakdown ---")
    for cat, amt in category_totals.items():
        pct = (amt / total_spent * 100) if total_spent > 0 else 0.0
        print(f"{cat:<12} : ₹{amt:>10,.2f}  ({pct:5.1f}%)")
    print("=================================================")


def main() -> None:
    expenses = load_expenses()
    budget = load_budget()

    print("=== Personal Expense Calculator ===")
    if budget is None:
        print("No budget found. Let's set one up first.")
        budget = set_budget_flow()

    while True:
        print("\nMenu:")
        print("1. Add expense")
        print("2. View all expenses")
        print("3. Edit an expense")
        print("4. Delete an expense")
        print("5. View summary & budget status")
        print("6. Update budget")
        print("7. Exit")

        choice = input("Select an option (1-7): ").strip()

        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            list_expenses(expenses)
        elif choice == "3":
            edit_expense(expenses)
        elif choice == "4":
            delete_expense(expenses)
        elif choice == "5":
            show_summary(expenses, budget)
        elif choice == "6":
            budget = set_budget_flow()
        elif choice == "7":
            save_expenses(expenses)
            print("Records saved to expenses.csv. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 7.")


if __name__ == "__main__":
    main()