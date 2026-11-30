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


def report():
    items = load()
    total = sum((Decimal(str(i["amount"])) for i in items), Decimal(0))
    print(f"Записей: {len(items)}, сумма: {total:.2f}")
    if not items:
        return
    by_cat = {}
    for i in items:
        cat = i["category"].strip().lower()
        by_cat[cat] = by_cat.get(cat, Decimal(0)) + Decimal(str(i["amount"]))
    for cat, s in sorted(by_cat.items(), key=lambda kv: -kv[1]):
        pct = s / total * 100 if total else Decimal(0)
        print(f"  {cat:<12} {s:>10.2f} {pct:>6.1f}%")


def main():
    args = sys.argv[1:]
    if not args:
        print("Использование:")
        print('  python expenses.py add 450 еда "обед"')
        print("  python expenses.py report")
        return
    try:
        if args[0] == "add":
            amount = Decimal(args[1].replace(",", ".").replace(" ", "").replace("\u00a0", ""))
            if not amount.is_finite() or amount <= 0:
                print(f"Сумма должна быть положительным числом, получено: {args[1]}")
                return
            add(amount, args[2], args[3] if len(args) > 3 else "")
        elif args[0] == "report":
            report()
        else:
            print(f"Неизвестная команда: {args[0]}. Есть: add, report")
    except IndexError:
        print('Не хватает аргументов. Пример: add 450 еда "обед"')
    except InvalidOperation:
        print(f"Сумма должна быть числом, получено: {args[1]}")


if __name__ == "__main__":
    main()
