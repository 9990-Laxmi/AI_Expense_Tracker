# AI Expense Tracker

A local-first personal finance app built with Python, Streamlit and SQLite. It includes transaction management, category budgets, analytics, CSV export, a Naive Bayes text classifier for expense categorization, statistical anomaly flags and a simple monthly trend forecast.

## Requirements
- Windows 10/11
- Python 3.10–3.13 recommended
- Internet connection for first-time package installation

This implementation intentionally avoids Pandas and NumPy in the app runtime because some Windows systems enforce Application Control policies that block compiled scientific Python DLLs. Streamlit's chart components may still use internal data handling, so if your Windows policy blocks those dependencies, ask your device administrator to review the specific blocked file. Do not disable security controls.

## Install on Windows (PowerShell)
Open this folder in VS Code, then run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Activation is optional. If PowerShell blocks `.ps1` activation scripts, use the `.venv\Scripts\python.exe` commands directly.

## Run

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the Local URL printed in the terminal (usually http://localhost:8501).

## Features
- Add income and expense transactions
- Edit and delete transactions
- SQLite persistence
- Category and monthly budgets with threshold alerts
- Spending summaries and category/month charts
- CSV export
- Naive Bayes expense-description classifier (needs at least 6 labelled expense rows across 2+ categories)
- Statistical high-spend anomaly flags (needs at least 5 expense records)
- Simple linear trend forecast (needs at least 2 months with expenses)

## Important limitations
- This is a portfolio/learning project, not regulated financial advice.
- The classifier and forecast require real user data. With little data, predictions are unavailable or unreliable.
- The anomaly detector flags unusually large values statistically; it does not detect fraud.
- The spending bands are descriptive buckets, not a trained clustering model.
- Data is stored in `expenses.db` beside the app. Back it up before deleting or moving the project.

## Project structure
```text
ai_expense_tracker/
├── app.py
├── database.py
├── analytics.py
├── ml_engine.py
├── reports.py
├── requirements.txt
└── README.md
```
