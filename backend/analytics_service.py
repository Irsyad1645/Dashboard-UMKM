"""Forecasting and operational alerts, independent of the HTTP and export layers."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

RISK_THRESHOLD = 55
ACTIVE_DAYS = 60


MODEL_LABELS = {
    "damped_hybrid": "Damped Trend + EWMA Biaya",
    "mean_hybrid": "Rata-rata 6 Bulan",
    "seasonal_inc_ewm_exp": "Musiman Kuartal + EWMA Biaya",
    "seasonal_hybrid": "Musiman Kuartal Adaptif",
}


def _trend(series, positions):
    x = np.arange(len(series)).reshape(-1, 1)
    return LinearRegression().fit(x, series).predict(np.asarray(positions).reshape(-1, 1))


def _r2(actual, predicted):
    denominator = np.sum((actual - actual.mean()) ** 2)
    if len(actual) < 2 or denominator == 0:
        return None
    return round(float(1 - np.sum((actual - predicted) ** 2) / denominator), 4)


def _ses(series, alpha=0.45):
    """Simple exponential smoothing so recent cost/level shifts carry higher weight."""
    if len(series) == 0:
        return 0.0
    level = float(series[0])
    for value in series[1:]:
        level = alpha * float(value) + (1.0 - alpha) * level
    return level


def _damped_holt_forecast(series, horizon=1, alpha=0.35, beta=0.15, phi=0.75):
    """Damped linear trend prevents unbounded extrapolation when growth slows."""
    if len(series) == 0:
        return np.zeros(horizon, dtype=float)
    if len(series) == 1:
        return np.repeat(float(series[0]), horizon)
    level = float(series[0])
    slope = float(series[1] - series[0])
    for value in series[1:]:
        prev_level = level
        level = alpha * float(value) + (1.0 - alpha) * (level + phi * slope)
        slope = beta * (level - prev_level) + (1.0 - beta) * phi * slope
    out = []
    phi_sum = 0.0
    for step in range(1, horizon + 1):
        phi_sum += phi ** step
        out.append(level + phi_sum * slope)
    return np.asarray(out, dtype=float)


def _predict_pair(model_name, income_hist, expense_hist, horizon=1):
    """Return non-negative (pred_income, pred_expense) vectors for `horizon` steps."""
    if model_name == "damped_hybrid":
        pred_inc = np.maximum(0.0, _damped_holt_forecast(income_hist, horizon))
        pred_exp = np.repeat(max(0.0, _ses(expense_hist)), horizon)
        return pred_inc, pred_exp
    if model_name == "mean_hybrid":
        mean_inc = max(0.0, float(np.mean(income_hist[-6:]))) if len(income_hist) else 0.0
        mean_exp = max(0.0, float(np.mean(expense_hist[-6:]))) if len(expense_hist) else 0.0
        return np.repeat(mean_inc, horizon), np.repeat(mean_exp, horizon)

    hist_i = [float(v) for v in income_hist]
    hist_e = [float(v) for v in expense_hist]
    ewm_e = _ses(expense_hist)
    pred_inc_list = []
    pred_exp_list = []
    for _ in range(horizon):
        if len(hist_i) >= 3:
            pi = 0.85 * hist_i[-3] + 0.15 * float(np.mean(hist_i[-3:]))
        else:
            pi = float(np.mean(hist_i)) if hist_i else 0.0
        pi = max(0.0, pi)
        if model_name == "seasonal_hybrid" and len(hist_e) >= 3:
            pe = max(0.0, 0.70 * hist_e[-3] + 0.30 * ewm_e)
            ewm_e = 0.45 * pe + 0.55 * ewm_e
        else:
            pe = max(0.0, ewm_e)
        pred_inc_list.append(pi)
        pred_exp_list.append(pe)
        hist_i.append(pi)
        hist_e.append(pe)
    return np.asarray(pred_inc_list, dtype=float), np.asarray(pred_exp_list, dtype=float)


def _select_model(income, expense, net, step):
    """Select the lowest-MSE strategy strictly from pre-`step` walk-forward errors."""
    pool = ["damped_hybrid", "mean_hybrid"]
    if step >= 6:
        pool.append("seasonal_inc_ewm_exp")
    if step >= 8:
        pool.append("seasonal_hybrid")
    val_start = max(3, step - 6)
    if step <= val_start:
        return "mean_hybrid"
    losses = {}
    for candidate in pool:
        sq_errors = []
        for j in range(val_start, step):
            pi, pe = _predict_pair(candidate, income[:j], expense[:j], horizon=1)
            sq_errors.append((net[j] - (pi[0] - pe[0])) ** 2)
        losses[candidate] = float(np.mean(sq_errors))
    return min(losses, key=losses.get)


def forecast(monthly, horizon, open_last=False):
    """Adaptive Hybrid forecast selected causally via walk-forward validation."""
    income = monthly.income.to_numpy(dtype=float)
    expenses = monthly.expense.to_numpy(dtype=float)
    net = income - expenses
    n = len(net)
    # Exclude an incomplete open month from fitting and scoring so partial cashflow does not skew R² or projections.
    eval_n = n - 1 if (open_last and n >= 4) else n
    baseline = _trend(net[:eval_n], range(n, n + horizon))
    start = max(3, eval_n - 6)

    hist_income = np.zeros(n, dtype=float)
    hist_hybrid = np.zeros(n, dtype=float)
    if n > 0:
        hist_income[0] = income[0]
        hist_hybrid[0] = net[0]
    for i in range(1, n):
        if i < 3:
            pi = max(0.0, float(np.mean(income[:i])))
            pe = max(0.0, float(np.mean(expenses[:i])))
        else:
            model_i = _select_model(income, expenses, net, i)
            pi_arr, pe_arr = _predict_pair(model_i, income[:i], expenses[:i], horizon=1)
            pi, pe = float(pi_arr[0]), float(pe_arr[0])
        hist_income[i] = pi
        hist_hybrid[i] = pi - pe

    final_model = _select_model(income[:eval_n], expenses[:eval_n], net[:eval_n], eval_n) if eval_n >= 3 else "mean_hybrid"
    step_offset = 1 if (open_last and n >= 4) else 0
    fut_income, fut_expense = _predict_pair(final_model, income[:eval_n], expenses[:eval_n], horizon=horizon + step_offset)
    fut_income = fut_income[step_offset:]
    fut_expense = fut_expense[step_offset:]
    fut_hybrid = fut_income - fut_expense

    pred_income = np.r_[hist_income, fut_income]
    hybrid = np.r_[hist_hybrid, fut_hybrid]

    test_actual = net[start:eval_n]
    test_pred = hist_hybrid[start:eval_n]
    error = test_actual - test_pred
    naive_pred = net[start - 1 : eval_n - 1] if eval_n > start else np.array([], dtype=float)
    train_end = min(eval_n, start)
    metrics = {
        "r2": _r2(net[1:train_end], hist_hybrid[1:train_end]) if train_end > 4 else None,
        "test_r2": _r2(test_actual, test_pred) if len(test_pred) else None,
        "naive_r2": _r2(test_actual, naive_pred) if len(naive_pred) else None,
        "test_months": len(test_pred),
        "mae": round(float(np.mean(np.abs(error)))) if len(test_pred) else None,
        "rmse": round(float(np.sqrt(np.mean(error ** 2)))) if len(test_pred) else None,
        "model_label": MODEL_LABELS[final_model],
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
