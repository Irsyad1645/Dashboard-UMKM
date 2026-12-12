"""Forecasting and operational alerts, independent of the HTTP and export layers."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

RISK_THRESHOLD = 55
ACTIVE_DAYS = 60


def _trend(series, positions):
    x = np.arange(len(series)).reshape(-1, 1)
    return LinearRegression().fit(x, series).predict(np.asarray(positions).reshape(-1, 1))


def _r2(actual, predicted):
    denominator = np.sum((actual - actual.mean()) ** 2)
    if len(actual) < 2 or denominator == 0:
        return None
    return round(float(1 - np.sum((actual - predicted) ** 2) / denominator), 4)


def forecast(monthly, horizon):
    """Hybrid = linear income trend less trailing mean expenses. Test one step ahead."""
    income = monthly.income.to_numpy(dtype=float)
    expenses = monthly.expense.to_numpy(dtype=float)
    net = income - expenses
    n = len(net)
    pred_income = np.maximum(0, _trend(income, range(n + horizon)))
    baseline = _trend(net, range(n, n + horizon))
    costs = monthly.expense.rolling(6, min_periods=1).mean().to_numpy()
    hybrid = pred_income - np.r_[costs, np.repeat(costs[-1], horizon)]
    # Refit on earlier months only. The full-history curve is separate from test scores.
    start = max(3, n - 6)
    test = np.array([max(0, _trend(income[:i], [i])[0]) - costs[i - 1] for i in range(start, n)])
    error = net[start:] - test
    metrics = {
        "r2": _r2(net, hybrid[:n]),
        "test_r2": _r2(net[start:], test) if len(test) else None,
        "test_months": len(test),
        "mae": round(float(np.mean(np.abs(error)))) if len(test) else None,
        "rmse": round(float(np.sqrt(np.mean(error ** 2)))) if len(test) else None,
    }
    table = []
    for i in range(n + horizon):
        future = i >= n
        table.append({
            "month": str(monthly.index[0] + i),
            "period": "Forecast" if future else "In-Sample",
            "actual_income": None if future else round(float(income[i])),
            "actual_expense": None if future else round(float(expenses[i])),
            "actual_net": None if future else round(float(net[i])),
            "pred_income": round(float(pred_income[i])),
            "pred_hybrid": round(float(hybrid[i])),
            "status": "Prediksi" if future else ("Untung" if net[i] >= 0 else "Rugi"),
            "tone": "yellow" if future else ("green" if net[i] >= 0 else "red"),
        })
    return {"table": table, "metrics": metrics}, [round(float(v)) for v in baseline]


def customer_risk(invoices, master, cutoff, months):
    """Only resolved payments and outstanding overdue invoices have known timeliness."""
    invoices = invoices.sort_values("Date").copy()
    paid = invoices.Status.eq("Paid") & invoices.Payment_Date.notna()
    overdue = invoices.Status.eq("Unpaid") & invoices.Due_Date.lt(cutoff)
    invoices["overdue"] = overdue
    invoices["delay"] = (invoices.Payment_Date.where(paid, cutoff) - invoices.Due_Date).dt.days.where(paid | overdue)
    alerts = []
    for cid, debts in invoices[overdue].groupby("Customer_ID"):
        oldest = debts.Due_Date.min()
        alerts.append({
            "id": cid, "name": debts.Customer.iloc[-1],
            "due_label": f"{oldest:%Y-%m-%d} · {(cutoff - oldest).days} hari lewat",
            "advice": f"Konfirmasi {len(debts)} tagihan lewat tempo senilai Rp {debts.Amount.sum():,.0f}.".replace(",", "."),
        })
    profiles = {p["Customer_ID"]: p for p in master}
    groups = dict(tuple(invoices.groupby("Customer_ID")))
    matrix, customers = [], []
    inactive = 0
    for cid in sorted(profiles.keys() | groups.keys()):
        profile = profiles.get(cid, {})
        group = groups.get(cid, invoices.iloc[:0])
        last = group.iloc[-1] if len(group) else {}
        gap = (cutoff - last["Date"]).days if len(group) else None
        active = profile["Status"] == "aktif" if profile else gap <= ACTIVE_DAYS
        if not active:
            inactive += 1
            continue
        name = last.get("Customer") or profile.get("Nama_Pelanggan") or cid
        segment = profile.get("Tipe") or last.get("Tipe_Pelanggan", "Lainnya")
        websites = max(0, int(profile.get("Jumlah_Website", last.get("Jumlah_Website", 0)) or 0))
        delays = group.delay.dropna()
        outstanding = group[group.overdue]
        has_debt = not outstanding.empty
        # Late score = observed late share, escalated to 100 for overdue debt.
        late = 100 if has_debt else round(100 * float((delays > 0).mean())) if len(delays) else 0
        # A recency indicator for monthly billing, not a churn probability.
        churn = min(100, round(100 * gap / ACTIVE_DAYS)) if gap is not None else 0
        status = ("Overdue" if has_debt else "Belum lunas" if group.Status.eq("Unpaid").any()
                  else "Tanpa transaksi" if gap is None else "Lunas")
        matrix.append({"id": cid, "name": name, "segment": segment, "websites": websites,
                       "x": late, "y": churn, "status": status})
        highest = max(late, churn)
        level = "Tinggi" if highest >= RISK_THRESHOLD else "Sedang" if highest >= 30 else "Rendah"
        customers.append({
            "id": cid, "name": name, "due": status, "amount": round(float(group.Amount.sum())),
            "debt": round(float(outstanding.Amount.sum())), "late": late, "churn": churn,
            "level": level, "tone": {"Tinggi": "red", "Sedang": "yellow", "Rendah": "green"}[level],
        })
    customers.sort(key=lambda c: (c["debt"], max(c["late"], c["churn"])), reverse=True)
    churn_risk = [c for c in customers if c["churn"] >= RISK_THRESHOLD]
    delays = invoices.delay.dropna()
    buckets = dict.fromkeys(range(-8, 9, 2), 0)
    for days in delays:
        # Keep early and late payments on their own sides of zero.
        day = int(np.sign(days) * min(8, 2 * np.ceil(abs(days) / 2)))
        buckets[day] += 1
    peak = max(1, max(buckets.values()))
    distribution = [{"day": d, "invoices": count, "height": round(110 * count / peak),
                     "tone": "green" if d <= 0 else "yellow" if d <= 4 else "red"}
                    for d, count in buckets.items()]
    return {
        "matrix": matrix, "customers": customers, "overdue_alerts": alerts,
        "delay_distribution": distribution,
        "kpis": {
            "active_clients": len(matrix), "inactive_clients": inactive,
            "hist_late_pct": round(100 * float((delays > 0).mean()), 1) if len(delays) else None,
            "late_risk_count": sum(c["late"] >= RISK_THRESHOLD for c in customers),
            "churn_risk_count": len(churn_risk),
            "churn_risk_revenue": round(sum(c["amount"] for c in churn_risk) / months),
        },
    }
