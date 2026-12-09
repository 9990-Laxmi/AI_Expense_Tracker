import streamlit as st
from datetime import date, datetime
from database import init_db, add_transaction, get_transactions, update_transaction, delete_transaction, set_budget, get_budgets
from analytics import summarize, category_totals, monthly_totals, detect_anomalies, forecast_next_month
from ml_engine import train_category_model, predict_category, evaluate_category_model, cluster_spending
from reports import transactions_to_csv

st.set_page_config(page_title="AI Expense Tracker", page_icon="💸", layout="wide")
init_db()

st.title("💸 AI Expense Tracker")
st.caption("Personal finance tracking, machine-learning categorization, anomaly detection and forecasting.")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Open", ["Dashboard", "Add transaction", "Transactions", "Budgets", "AI Insights", "Reports"])
    st.divider()
    st.caption("Data is stored locally in SQLite on this computer.")

rows = get_transactions()
summary = summarize(rows)

if page == "Dashboard":
    st.subheader("Financial overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total income", f"₹{summary['income']:,.2f}")
    c2.metric("Total expenses", f"₹{summary['expenses']:,.2f}")
    c3.metric("Net balance", f"₹{summary['balance']:,.2f}")
    c4.metric("Transactions", str(summary["count"]))
    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader("Spending by category")
        cats = category_totals(rows)
        if cats:
            st.bar_chart(cats)
        else:
            st.info("Add expense transactions to see category analytics.")
    with right:
        st.subheader("Monthly income and expenses")
        monthly = monthly_totals(rows)
        if monthly:
            st.line_chart(monthly)
        else:
            st.info("Monthly trends will appear after adding transactions.")
    st.subheader("Recent transactions")
    for r in rows[:8]:
        st.write(f"**{r['date']} · {r['description']}** — {r['type']} · {r['category']} · ₹{r['amount']:,.2f}")

elif page == "Add transaction":
    st.subheader("Add income or expense")
    with st.form("transaction_form", clear_on_submit=True):
        kind = st.selectbox("Type", ["expense", "income"])
        description = st.text_input("Description", placeholder="e.g. grocery shopping")
        amount = st.number_input("Amount (₹)", min_value=0.01, step=50.0)
        category = st.selectbox("Category", ["Auto-detect", "Food", "Travel", "Shopping", "Bills", "Health", "Education", "Salary", "Entertainment", "Other"])
        tx_date = st.date_input("Date", value=date.today())
        note = st.text_input("Notes (optional)")
        save = st.form_submit_button("Save transaction", type="primary")
    if save:
        if not description.strip():
            st.error("Please enter a description.")
        else:
            actual_category = category
            if category == "Auto-detect":
                actual_category = predict_category(description, rows) or "Other"
            add_transaction(tx_date.isoformat(), description.strip(), kind, actual_category, float(amount), note.strip())
            st.success(f"Saved. Category: {actual_category}")
            st.rerun()

elif page == "Transactions":
    st.subheader("Manage transactions")
    if not rows:
        st.info("No transactions yet.")
    else:
        search = st.text_input("Search description or category")
        filtered = [r for r in rows if search.lower() in (r["description"] + " " + r["category"]).lower()]
        for r in filtered:
            with st.expander(f"{r['date']} | {r['description']} | ₹{r['amount']:,.2f}"):
                st.write(f"Type: {r['type']} · Category: {r['category']} · Notes: {r['notes'] or '-'}")
                a, b = st.columns(2)
                with a:
                    if st.button("Delete", key=f"del_{r['id']}"):
                        delete_transaction(r["id"])
                        st.rerun()
                with b:
                    with st.form(f"edit_{r['id']}"):
                        new_desc = st.text_input("Description", r["description"])
                        new_amount = st.number_input("Amount", min_value=0.01, value=float(r["amount"]), key=f"amt_{r['id']}")
                        new_cat = st.text_input("Category", r["category"], key=f"cat_{r['id']}")
                        if st.form_submit_button("Update"):
                            update_transaction(r["id"], new_desc.strip(), new_amount, new_cat.strip())
                            st.success("Updated")
                            st.rerun()

elif page == "Budgets":
    st.subheader("Monthly category budgets")
    with st.form("budget_form"):
        month = st.text_input("Month (YYYY-MM)", value=date.today().strftime("%Y-%m"))
        category = st.selectbox("Category", ["Food", "Travel", "Shopping", "Bills", "Health", "Education", "Entertainment", "Other"])
        limit = st.number_input("Monthly limit (₹)", min_value=1.0, step=500.0)
        submitted = st.form_submit_button("Save budget")
    if submitted:
        try:
            datetime.strptime(month, "%Y-%m")
            set_budget(month, category, float(limit))
            st.success("Budget saved.")
        except ValueError:
            st.error("Month must use YYYY-MM format.")
    budgets = get_budgets()
    if budgets:
        st.subheader("Budget status")
        for b in budgets:
            spent = sum(float(x["amount"]) for x in rows if x["type"] == "expense" and x["category"] == b["category"] and x["date"].startswith(b["month"]))
            ratio = spent / b["limit"] if b["limit"] else 0
            st.write(f"**{b['month']} · {b['category']}** — ₹{spent:,.2f} / ₹{b['limit']:,.2f}")
            st.progress(min(ratio, 1.0))
            if ratio >= 1:
                st.error("Budget exceeded.")
            elif ratio >= .8:
                st.warning("You have used at least 80% of this budget.")

elif page == "AI Insights":
    st.subheader("Machine-learning and financial insights")
    if not rows:
        st.info("Add transactions first. Insights need actual transaction history.")
    else:
        expenses = [r for r in rows if r["type"] == "expense"]
        st.markdown("**Spending observations**")
        if expenses:
            cats = category_totals(rows)
            if cats:
                top = max(cats, key=cats.get)
                st.write(f"- Highest recorded spending category: **{top}** (₹{cats[top]:,.2f}).")
            avg = sum(float(r["amount"]) for r in expenses) / len(expenses)
            st.write(f"- Average expense transaction: **₹{avg:,.2f}**.")
            anomalies = detect_anomalies(expenses)
            if anomalies:
                st.warning(f"Potential unusual transactions: {len(anomalies)}. These are statistical flags, not proof of fraud.")
                for a in anomalies:
                    st.write(f"- {a['date']} · {a['description']} · ₹{a['amount']:,.2f} ({a['reason']})")
            else:
                st.success("No unusually large expenses detected using the current simple statistical rule.")
        st.divider()
        st.markdown("**Expense category ML model**")
        model = train_category_model(rows)
        if model:
            st.write(f"Model trained on {model['samples']} labelled transactions.")
            test = st.text_input("Try a transaction description", "coffee and snacks")
            if st.button("Predict category"):
                st.info(f"Predicted category: **{predict_category(test, rows)}**")
            metrics = evaluate_category_model(rows)
            if metrics:
                st.write(f"Holdout accuracy: {metrics['accuracy']:.1%} ({metrics['tested']} test records).")
        else:
            st.info("Add at least 6 labelled transactions across 2 or more categories to train the text classifier.")
        st.divider()
        st.markdown("**Spending groups**")
        groups = cluster_spending(rows)
        if groups:
            for label, amount in groups.items():
                st.write(f"- {label}: ₹{amount:,.2f}")
        forecast = forecast_next_month(rows)
        if forecast is not None:
            st.divider()
            st.markdown("**Next-month expense estimate**")
            st.metric("Estimated expenses", f"₹{forecast:,.2f}")
            st.caption("A simple trend estimate from available monthly history; not a guarantee. More history improves usefulness.")

elif page == "Reports":
    st.subheader("Export your data")
    st.write(f"{len(rows)} transaction(s) currently stored.")
    st.download_button("Download transactions as CSV", data=transactions_to_csv(rows), file_name="expense_transactions.csv", mime="text/csv")
    st.caption("The CSV includes transaction dates, descriptions, types, categories, amounts and notes.")
