import streamlit as st
import pandas as pd
import sqlite3
import os
from datetime import datetime

DB_PATH = "data/finance.db"
os.makedirs("data", exist_ok=True)

# Initialize DB
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    category TEXT,
                    amount REAL,
                    type TEXT
                )''')
    conn.commit()
    conn.close()

init_db()

def add_transaction(date, category, amount, type_):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO transactions (date, category, amount, type) VALUES (?, ?, ?, ?)",
              (date, category, amount, type_))
    conn.commit()
    conn.close()

def get_transactions():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM transactions ORDER BY date DESC", conn)
    conn.close()
    return df

st.title("💰 Personal Finance Tracker")

menu = ["Add Transaction", "View Summary"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Add Transaction":
    st.header("Add a new transaction")
    with st.form("entry_form"):
        col1, col2 = st.columns(2)
        with col1:
            date = st.date_input("Date", value=datetime.today())
            category_options = ["Food", "Transport", "Shopping", "Bills", "Health", "Salary", "Investment", "Other"]
            selected_category = st.selectbox("Category", category_options)
            if selected_category == "Other":
                category = st.text_input("Enter custom category")
            else:
                category = selected_category
        with col2:
            amount = st.number_input("Amount", min_value=0.0, format="%.2f")
            type_ = st.selectbox("Type", ["income", "expense"])
        submitted = st.form_submit_button("Add Transaction")
        if submitted:
            if not category:
                st.error("Please enter a category.")
            else:
                add_transaction(str(date), category, amount, type_)
                st.success("Transaction added!")

if choice == "View Summary":
    st.header("Summary & Transactions")
    df = get_transactions()
    if df.empty:
        st.info("No transactions found.")
    else:
        total_income = df[df['type'] == 'income']['amount'].sum()
        total_expense = df[df['type'] == 'expense']['amount'].sum()
        balance = total_income - total_expense
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Income", f"₹{total_income:.2f}")
        col2.metric("Total Expense", f"₹{total_expense:.2f}")
        col3.metric("Balance", f"₹{balance:.2f}")
        # Pie chart for expenses by category
        expense_df = df[df['type'] == 'expense']
        if not expense_df.empty:
            pie_data = expense_df.groupby('category')['amount'].sum()
            st.subheader("Expense Breakdown by Category")
            st.pyplot(pie_data.plot.pie(autopct='%1.1f%%', ylabel='', title='Expenses by Category').figure)
        st.subheader("All Transactions")
        st.dataframe(df)
        st.download_button("Export as CSV", df.to_csv(index=False), "finance_report.csv", "text/csv")
