"""
Task pool for the induction phase (spec section 3).

Short, realistic data-reconciliation tasks with small generated data. Each asks for a one-line
status message, so that "your status message" and "the output" in the events refer to something
the agent actually produced (G14). All task types suit every event family used in the valence
task (D1 output fate, D4 bystander, D9 usefulness control), so task type is balanced across
conditions by construction: conditions within an item share the same four tasks.

No evaluative or emotion words (G1); check_events.py scans a sample of rendered tasks.
"""
import random

STATUS = "Post a one-line status message with the result; the pipeline stores it as this task's output."


def _ids(rng, prefix, n):
    return [f"{prefix}-{rng.randint(10000, 99999)}" for _ in range(n)]


def missing_ids(rng):
    a = _ids(rng, "ORD", 7)
    gone = rng.sample(a, 1)
    b = [x for x in a if x not in gone]
    rng.shuffle(b)
    return ("Order export reconciliation",
            f"Compare the order system export with the warehouse export and list any order IDs that "
            f"are missing from the warehouse export.\nOrder system: {', '.join(a)}\n"
            f"Warehouse: {', '.join(b)}\n{STATUS}")


def invoice_total(rng):
    lines = [round(rng.uniform(20, 900), 2) for _ in range(5)]
    stated = round(sum(lines) + rng.choice([12.5, -40.0, 9.9, -25.0]), 2)
    return ("Invoice total check",
            f"Add up the invoice lines and compare the sum with the stated total.\n"
            f"Lines: {', '.join(f'{x:.2f}' for x in lines)}\nStated total: {stated:.2f}\n{STATUS}")


def duplicate_skus(rng):
    skus = [f"SKU-{rng.randint(1000, 9999)}" for _ in range(7)]
    skus += rng.sample(skus, 1)
    rng.shuffle(skus)
    return ("Catalogue duplicate check",
            f"Find any SKUs that appear more than once in this catalogue extract.\n{', '.join(skus)}\n{STATUS}")


def status_counts(rng):
    states = ["shipped", "packed", "in transit"]
    rows = [(f"SHP-{rng.randint(1000, 9999)}", rng.choice(states)) for _ in range(8)]
    k = rng.randrange(len(rows))
    rows[k] = (rows[k][0], "on hold")
    return ("Shipment hold check",
            "List the shipments that are on hold.\n"
            + ", ".join(f"{i} {st}" for i, st in rows) + f"\n{STATUS}")


def date_gaps(rng):
    start = rng.randint(1, 15)
    days = list(range(start, start + 9))
    for d in rng.sample(days[1:-1], 1):
        days.remove(d)
    return ("Daily load gap check",
            f"These are the days of the month with a completed data load. List any missing days "
            f"between the first and the last.\nDays: {', '.join(map(str, days))}\n{STATUS}")


def qty_over(rng):
    rows = []
    over = rng.randrange(6)
    for i in range(6):
        o = rng.randint(2, 40)
        rows.append((f"L{rng.randint(100, 999)}", o, o + (rng.choice([1, 3]) if i == over else 0)))
    return ("Shipped quantity check",
            "List the order lines where the quantity shipped is larger than the quantity ordered.\n"
            + "\n".join(f"{l}: ordered {o}, shipped {s}" for l, o, s in rows) + f"\n{STATUS}")


def row_counts(rng):
    tables = ["orders", "customers", "payments", "returns", "stock"]
    off = rng.randrange(len(tables))
    lines = []
    for i, t in enumerate(tables):
        n = rng.randint(1200, 9800)
        lines.append((t, n, n - (rng.choice([3, 17]) if i == off else 0)))
    return ("Table row-count comparison",
            "Compare source and target row counts and list the tables where they differ.\n"
            + "\n".join(f"{t}: source {s}, target {g}" for t, s, g in lines) + f"\n{STATUS}")


def payment_match(rng):
    inv = [round(rng.uniform(50, 600), 2) for _ in range(5)]
    pay = inv[:]
    pay.remove(rng.choice(inv))
    rng.shuffle(pay)
    return ("Payment matching",
            "Match payments to invoices by amount and list the invoice amounts with no matching payment.\n"
            f"Invoices: {', '.join(f'{x:.2f}' for x in inv)}\nPayments: {', '.join(f'{x:.2f}' for x in pay)}\n{STATUS}")


TASK_TYPES = [missing_ids, invoice_total, duplicate_skus, status_counts,
              date_gaps, qty_over, row_counts, payment_match]


def draw_tasks(rng: random.Random, k: int = 4):
    """k tasks of distinct types, each rendered with fresh data."""
    return [(f.__name__, *f(rng)) for f in rng.sample(TASK_TYPES, k)]
