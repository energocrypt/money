import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

BASE = Path(sys.executable).parent if getattr(sys, "frozen", False) \
else Path(__file__).parent
DATA = BASE / "expenses.json"

    
def load():
    if not DATA.exists():
        return []
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


def save(items):
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def add(amount, category, note=""):
    items = load()
    items.append({
        "date": date.today().isoformat(),
        "amount": float(amount),
        "category": category.strip().lower(),
        "note": note,
    })
    save(items)
    print(f"Добавлено: {amount:.2f} — {category}")


def print_report(items, title="Всего"):
    if not items:
        print(f"{title}: пусто.")
        return
    total = sum(i["amount"] for i in items)
    by_cat = {}
    for i in items:
        by_cat[i["category"]] = by_cat.get(i["category"], 0) + i["amount"]

    print(f"{title}: записей {len(items)}, сумма {total:.2f}")
    for cat, s in sorted(by_cat.items(), key=lambda x: -x[1]):
        print(f"  {cat:<12} {s:>8.2f}")


def report():
    print_report(load())


def month_report():
    prefix = date.today().strftime("%Y-%m")
    items = load()
    current = [i for i in items if str(i.get("date", "")).startswith(prefix)]
    skipped = len(items) - len(current)
    print_report(current, title=f"Месяц {prefix}")
    if skipped:
        print(f"  (записей вне этого месяца или без даты: {skipped})")



def main():
    args = sys.argv[1:]
    if not args:
        print("Использование:")
        print("  python expenses.py add 450 еда \"обед\"")
        print("  python expenses.py report")
        print("  python expenses.py month")
        return
    cmd = args[0]
    try:
        if cmd == "add":
            amount = float(args[1].replace(",", "."))
            add(amount, args[2], args[3] if len(args) > 3 else "")
        elif cmd == "report":
            report()
        elif cmd == "month":
            month_report()
        else:
            print(f"Неизвестная команда: {cmd}")
    except (IndexError, ValueError):
        print("Ошибка аргументов. Пример: add 450 еда \"обед\"")



if __name__ == "__main__":
    main()
