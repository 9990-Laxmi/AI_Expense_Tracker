from collections import defaultdict
from datetime import datetime

def summarize(rows):
    income = sum(float(r["amount"]) for r in rows if r["type"] == "income")
    expenses = sum(float(r["amount"]) for r in rows if r["type"] == "expense")
    return {"income": income, "expenses": expenses, "balance": income-expenses, "count": len(rows)}

def category_totals(rows):
    totals = defaultdict(float)
    for r in rows:
        if r["type"] == "expense":
            totals[r["category"]] += float(r["amount"])
    return dict(sorted(totals.items(), key=lambda x: x[1], reverse=True))

def monthly_totals(rows):
    totals = defaultdict(lambda: {"Income": 0.0, "Expenses": 0.0})
    for r in rows:
        month = r["date"][:7]
        key = "Income" if r["type"] == "income" else "Expenses"
        totals[month][key] += float(r["amount"])
    return {m: v for m, v in sorted(totals.items())}

def detect_anomalies(expenses):
    values = [float(r["amount"]) for r in expenses]
    if len(values) < 5:
        return []
    mean = sum(values)/len(values)
    variance = sum((x-mean)**2 for x in values)/len(values)
    sd = variance**0.5
    if sd == 0:
        return []
    return [dict(r, reason=f"Amount is more than 2 standard deviations above average (₹{mean:,.2f})")
            for r in expenses if float(r["amount"]) > mean + 2*sd]

def forecast_next_month(rows):
    monthly = monthly_totals(rows)
    values = [v["Expenses"] for v in monthly.values() if v["Expenses"] > 0]
    if len(values) < 2:
        return None
    # Simple linear trend forecast, constrained to non-negative values.
    n = len(values)
    xs = list(range(n))
    xbar, ybar = sum(xs)/n, sum(values)/n
    denom = sum((x-xbar)**2 for x in xs)
    slope = sum((x-xbar)*(y-ybar) for x,y in zip(xs, values))/denom if denom else 0
    return max(0.0, ybar + slope*n)
