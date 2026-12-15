
import streamlit as st
import pandas as pd
from supabase import create_client


# -----------------------------
# SUPABASE CONNECTION
# -----------------------------
@st.cache_resource
def get_supabase_client():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


# -----------------------------
# EXPENSE FUNCTIONS
# -----------------------------
def add_expense(supabase, item_ar, item_en, amount, currency, category, expense_date):
    legacy_name = item_en if item_en else item_ar

    record = {
        "item": legacy_name,
        "item_ar": item_ar,
        "item_en": item_en,
        "amount": float(amount),
        "currency": currency,
        "category": category,
        "expense_date": str(expense_date)
    }

    return supabase.table("expenses").insert(record).execute()


def get_expenses(supabase):
    response = (
        supabase.table("expenses")
        .select("*")
        .order("expense_date", desc=True)
        .order("id", desc=True)
        .execute()
    )

    columns = [
        "id", "item", "item_ar", "item_en",
        "amount", "currency", "category",
        "expense_date", "created_at"
    ]

    if not response.data:
        return pd.DataFrame(columns=columns)

    return pd.DataFrame(response.data)


# -----------------------------
# BUDGET FUNCTIONS
# -----------------------------
def save_budget(supabase, budget_month, category, currency, amount):
    record = {
        "budget_month": str(budget_month),
        "category": category,
        "currency": currency,
        "budget_amount": float(amount)
    }

    return (
        supabase.table("budgets")
        .upsert(
            record,
            on_conflict="budget_month,category,currency"
        )
        .execute()
    )


def get_budgets(supabase, budget_month):
    response = (
        supabase.table("budgets")
        .select("*")
        .eq("budget_month", str(budget_month))
        .order("category")
        .execute()
    )

    if not response.data:
        return pd.DataFrame(
            columns=[
                "id", "budget_month", "category",
                "currency", "budget_amount"
            ]
        )

    return pd.DataFrame(response.data)


def delete_budget(supabase, budget_id):
    return (
        supabase.table("budgets")
        .delete()
        .eq("id", int(budget_id))
        .execute()
    )
