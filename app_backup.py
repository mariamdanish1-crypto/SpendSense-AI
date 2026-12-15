
import streamlit as st
import pandas as pd
import plotly.express as px
import json
import tempfile
import os
from datetime import date
from supabase import create_client
from google import genai
from google.genai import types

# -----------------------------
# PAGE SETTINGS
# -----------------------------
st.set_page_config(
    page_title="SpendSense AI",
    page_icon="💰",
    layout="wide"
)

MODEL_NAME = "gemini-3.8-flash"

PASTEL_COLORS = [
    "#A8C3A0", "#E8AEB7", "#B9AEDC",
    "#F4C6A6", "#F2D98D", "#B5D8C0",
    "#D9B8A7"
]

CURRENCIES = ["SAR", "PKR", "USD", "AED", "EUR", "GBP"]

CATEGORIES = [
    "Groceries", "Household", "Personal Care",
    "Clothing", "Electronics", "Transport",
    "Bills", "Medicine", "Other"
]

CATEGORY_AR = {
    "Groceries": "البقالة",
    "Household": "مستلزمات المنزل",
    "Personal Care": "العناية الشخصية",
    "Clothing": "الملابس",
    "Electronics": "الإلكترونيات",
    "Transport": "المواصلات",
    "Bills": "الفواتير",
    "Medicine": "الأدوية",
    "Other": "أخرى"
}

TEXT = {
    "English": {
        "title": "💰 SpendSense AI",
        "subtitle": "Your smart household expense tracker",
        "language": "App language",
        "add": "➕ Add a New Expense",
        "arabic_name": "Arabic product name",
        "english_name": "English product name",
        "amount": "Amount",
        "currency": "Currency",
        "category": "Category",
        "date": "Date",
        "save": "Save Expense",
        "saved": "Expense saved successfully!",
        "enter_item": "Please enter a product name.",
        "scanner": "📸 AI Receipt Scanner",
        "scanner_help": "Upload a receipt in Arabic or English. Gemini will extract both product names, prices and categories.",
        "choose": "Choose a receipt",
        "scan": "✨ Scan Receipt with Gemini",
        "reading": "Gemini is reading and translating your receipt...",
        "failed": "Receipt scanning failed.",
        "review": "📝 Review Your Receipt",
        "review_help": "Check both product names, prices and categories before saving.",
        "store": "Store",
        "receipt_date": "Receipt date",
        "receipt_currency": "Receipt currency",
        "confirm": "✅ Confirm & Save Expenses",
        "check": "Please check all product names and prices before confirming.",
        "saved_count": "Successfully saved",
        "expenses": "expenses!",
        "no_valid": "No valid expenses to save.",
        "dashboard": "📊 Expense Dashboard",
        "empty": "No expenses recorded yet.",
        "total": "💵 Total Spending",
        "items": "🛒 Spending by Item",
        "category_breakdown": "📂 Category Breakdown",
        "monthly": "📅 Monthly Spending Trend",
        "history": "📜 Transaction History",
        "all_under": "All spending is currently under",
        "trend_info": "Monthly trend will appear after you record expenses in two or more months.",
        "date_col": "Date",
        "item_col": "Item",
        "amount_col": "Amount",
        "currency_col": "Currency",
        "category_col": "Category",
        "file_size": "Please upload a file smaller than 15 MB.",
        "not_found": "Gemini could not find readable products. Try a clearer receipt.",
        "found": "Found",
        "products": "products!",
        "footer": "SpendSense AI | Household Expense Tracker 🌸",
        "arabic_col": "Arabic Name",
        "english_col": "English Name",
        "insights": "🧠 Smart Spending Insights",
        "insights_help": "Discover patterns in your household spending.",
        "period": "Analysis period",
        "all_time": "All time",
        "custom": "Custom date range",
        "start_date": "Start date",
        "end_date": "End date",
        "no_insights": "No expenses found in this date range.",
        "insight_category": "🏆 Highest spending category",
        "insight_products": "💸 Top 5 products by spending",
        "insight_frequent": "🔁 Frequently purchased products",
        "insight_alerts": "🚦 Spending observations",
        "no_category": "No category information available.",
        "no_products": "No product information available.",
        "no_frequent": "No products have been purchased repeatedly in this period.",
        "no_alerts": "No notable spending patterns detected yet.",
        "share": "of spending",
        "times": "times",
        "concentration": "Spending is concentrated in",
        "concentration_detail": "accounts for",
        "repeat_alert": "You purchased",
        "repeat_detail": "at least 3 times in this period.",
        "currency_note": "Each currency is analysed separately. Different currencies are never added together.",
        "category_col_insight": "Category",
        "share_col": "Share",
        "product_col": "Product",
        "count_col": "Purchase count",
        "spent_col": "Total spent",
        "ai_analysis": "🤖 Gemini Spending Explanation",
        "ai_help": "Ask Gemini to explain your spending patterns and suggest practical ways to manage expenses.",
        "ai_button": "✨ Explain My Spending",
        "ai_loading": "Gemini is analysing your spending summaries...",
        "ai_error": "Could not generate the analysis.",
        "ai_note": "This analysis is based on recorded expenses and saved budgets.",
        "budget_title": "🎯 Monthly Category Budgets",
        "budget_help": "Set a monthly spending limit for each category and track your progress.",
        "budget_month": "Budget month",
        "budget_category": "Budget category",
        "budget_amount": "Monthly budget limit",
        "budget_save": "Save Budget",
        "budget_saved": "Budget saved successfully!",
        "budget_invalid": "Please enter a valid budget amount.",
        "budget_status": "Budget progress",
        "budget_spent": "Spent",
        "budget_limit": "Budget",
        "budget_left": "Remaining",
        "budget_over": "Over budget",
        "budget_used": "used",
        "budget_no_data": "No budgets set for this month yet.",
        "budget_currency": "Budget currency",
        "budget_set": "Set or update a budget",
        "budget_exceeded": "Budget exceeded",
        "budget_warning": "You have exceeded your budget for",
        "budget_ok": "Within budget",
        "budget_no_expenses": "No spending recorded in this category yet.",
        "budget_delete": "Delete this budget",
        "budget_deleted": "Budget deleted.",
        "budget_delete_confirm": "Are you sure you want to delete this budget?",
        "budget_month_note": "Budgets are saved separately for each month, category and currency."
    },

    "Arabic": {
        "title": "💰 سبيند سينس AI",
        "subtitle": "متتبع ذكي لمصروفات المنزل",
        "language": "لغة التطبيق",
        "add": "➕ إضافة مصروف جديد",
        "arabic_name": "اسم المنتج بالعربية",
        "english_name": "اسم المنتج بالإنجليزية",
        "amount": "المبلغ",
        "currency": "العملة",
        "category": "الفئة",
        "date": "التاريخ",
        "save": "حفظ المصروف",
        "saved": "تم حفظ المصروف بنجاح!",
        "enter_item": "يرجى إدخال اسم المنتج.",
        "scanner": "📸 ماسح الفواتير الذكي",
        "scanner_help": "ارفع فاتورة بالعربية أو الإنجليزية. سيستخرج Gemini أسماء المنتجات والأسعار والفئات باللغتين.",
        "choose": "اختر فاتورة",
        "scan": "✨ فحص الفاتورة باستخدام Gemini",
        "reading": "يقوم Gemini بقراءة فاتورتك وترجمتها...",
        "failed": "فشل فحص الفاتورة.",
        "review": "📝 مراجعة الفاتورة",
        "review_help": "راجع أسماء المنتجات باللغتين والأسعار والفئات قبل الحفظ.",
        "store": "المتجر",
        "receipt_date": "تاريخ الفاتورة",
        "receipt_currency": "عملة الفاتورة",
        "confirm": "✅ تأكيد وحفظ المصروفات",
        "check": "يرجى مراجعة أسماء المنتجات والأسعار قبل التأكيد.",
        "saved_count": "تم حفظ",
        "expenses": "مصروفات بنجاح!",
        "no_valid": "لا توجد مصروفات صالحة للحفظ.",
        "dashboard": "📊 لوحة المصروفات",
        "empty": "لا توجد مصروفات مسجلة حتى الآن.",
        "total": "💵 إجمالي الإنفاق",
        "items": "🛒 الإنفاق حسب المنتج",
        "category_breakdown": "📂 توزيع المصروفات حسب الفئة",
        "monthly": "📅 الإنفاق الشهري",
        "history": "📜 سجل المعاملات",
        "all_under": "جميع المصروفات حالياً ضمن فئة",
        "trend_info": "سيظهر الاتجاه الشهري بعد تسجيل المصروفات في شهرين أو أكثر.",
        "date_col": "التاريخ",
        "item_col": "المنتج",
        "amount_col": "المبلغ",
        "currency_col": "العملة",
        "category_col": "الفئة",
        "file_size": "يرجى رفع ملف أصغر من 15 ميجابايت.",
        "not_found": "لم يتم العثور على منتجات واضحة. جرب فاتورة أكثر وضوحاً.",
        "found": "تم العثور على",
        "products": "منتجات!",
        "footer": "سبيند سينس AI | متتبع مصروفات المنزل 🌸",
        "arabic_col": "الاسم بالعربية",
        "english_col": "الاسم بالإنجليزية",
        "insights": "🧠 تحليلات الإنفاق الذكية",
        "insights_help": "اكتشف أنماط الإنفاق في منزلك.",
        "period": "فترة التحليل",
        "all_time": "كل الفترات",
        "custom": "فترة زمنية مخصصة",
        "start_date": "تاريخ البداية",
        "end_date": "تاريخ النهاية",
        "no_insights": "لا توجد مصروفات في هذه الفترة.",
        "insight_category": "🏆 الفئة الأعلى إنفاقاً",
        "insight_products": "💸 أعلى 5 منتجات من حيث الإنفاق",
        "insight_frequent": "🔁 المنتجات الأكثر تكراراً",
        "insight_alerts": "🚦 ملاحظات الإنفاق",
        "no_category": "لا توجد معلومات عن الفئات.",
        "no_products": "لا توجد معلومات عن المنتجات.",
        "no_frequent": "لا توجد منتجات تم شراؤها بشكل متكرر خلال هذه الفترة.",
        "no_alerts": "لم يتم اكتشاف أنماط ملحوظة حتى الآن.",
        "share": "من الإنفاق",
        "times": "مرات",
        "concentration": "يتركز الإنفاق في فئة",
        "concentration_detail": "تمثل",
        "repeat_alert": "لقد اشتريت",
        "repeat_detail": "3 مرات أو أكثر خلال هذه الفترة.",
        "currency_note": "يتم تحليل كل عملة بشكل منفصل ولا يتم جمع العملات المختلفة معاً.",
        "category_col_insight": "الفئة",
        "share_col": "النسبة",
        "product_col": "المنتج",
        "count_col": "عدد المشتريات",
        "spent_col": "إجمالي الإنفاق",
        "ai_analysis": "🤖 تحليل الإنفاق بواسطة Gemini",
        "ai_help": "دع Gemini يشرح أنماط إنفاقك ويقترح طرقاً عملية لإدارة المصروفات.",
        "ai_button": "✨ حلل إنفاقي",
        "ai_loading": "يقوم Gemini بتحليل ملخصات إنفاقك...",
        "ai_error": "تعذر إنشاء التحليل.",
        "ai_note": "يعتمد هذا التحليل على المصروفات المسجلة والميزانيات المحفوظة.",
        "budget_title": "🎯 الميزانيات الشهرية حسب الفئة",
        "budget_help": "حدد حداً شهرياً للإنفاق في كل فئة وتابع تقدمك.",
        "budget_month": "شهر الميزانية",
        "budget_category": "فئة الميزانية",
        "budget_amount": "حد الميزانية الشهري",
        "budget_save": "حفظ الميزانية",
        "budget_saved": "تم حفظ الميزانية بنجاح!",
        "budget_invalid": "يرجى إدخال مبلغ ميزانية صحيح.",
        "budget_status": "تقدم الميزانية",
        "budget_spent": "الإنفاق",
        "budget_limit": "الميزانية",
        "budget_left": "المتبقي",
        "budget_over": "تجاوز الميزانية",
        "budget_used": "مستخدم",
        "budget_no_data": "لم يتم تحديد ميزانيات لهذا الشهر بعد.",
        "budget_currency": "عملة الميزانية",
        "budget_set": "إضافة أو تحديث ميزانية",
        "budget_exceeded": "تم تجاوز الميزانية",
        "budget_warning": "لقد تجاوزت ميزانيتك لفئة",
        "budget_ok": "ضمن الميزانية",
        "budget_no_expenses": "لا توجد مصروفات مسجلة في هذه الفئة حتى الآن.",
        "budget_delete": "حذف هذه الميزانية",
        "budget_deleted": "تم حذف الميزانية.",
        "budget_delete_confirm": "هل أنت متأكد من حذف هذه الميزانية؟",
        "budget_month_note": "يتم حفظ الميزانيات بشكل منفصل لكل شهر وفئة وعملة."
    }
}


# -----------------------------
# APP PASSWORD
# -----------------------------
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if not st.session_state["authenticated"]:
    st.title("🔐 SpendSense AI")
    st.write("Enter your private app password to continue.")
    entered_password = st.text_input("App password", type="password")

    if st.button("Unlock SpendSense"):
        if entered_password == st.secrets["APP_PASSWORD"]:
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect password. Please try again.")

    st.stop()


# -----------------------------
# SUPABASE CONNECTION
# -----------------------------
@st.cache_resource
def get_supabase_client():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


try:
    supabase = get_supabase_client()
except Exception as error:
    st.error("Could not connect to the database.")
    st.caption(str(error))
    st.stop()


# -----------------------------
# LANGUAGE SELECTOR
# -----------------------------
if "app_language" not in st.session_state:
    st.session_state["app_language"] = "English"

language = st.selectbox(
    "🌐 Language / اللغة",
    ["English", "Arabic"],
    format_func=lambda x: "English" if x == "English" else "العربية",
    key="app_language"
)

T = TEXT[language]

if language == "Arabic":
    st.markdown("""
        <style>
        .stApp { direction: rtl; text-align: right; }
        .stMarkdown, .stText, label, p, h1, h2, h3 {
            text-align: right;
        }
        </style>
    """, unsafe_allow_html=True)

st.title(T["title"])
st.caption(T["subtitle"])


# -----------------------------
# DATABASE FUNCTIONS
# -----------------------------
def add_expense(item_ar, item_en, amount, currency, category, expense_date):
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


def get_expenses():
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


def save_budget(budget_month, category, currency, amount):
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


def get_budgets(budget_month):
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


def delete_budget(budget_id):
    return (
        supabase.table("budgets")
        .delete()
        .eq("id", int(budget_id))
        .execute()
    )


# -----------------------------
# CATEGORY HELPERS
# -----------------------------
def display_category(category):
    if language == "Arabic":
        return CATEGORY_AR.get(category, category)
    return category


def category_from_display(category):
    if category in CATEGORIES:
        return category

    for english, arabic in CATEGORY_AR.items():
        if category == arabic:
            return english

    return "Other"


DISPLAY_CATEGORIES = [
    display_category(category) for category in CATEGORIES
]


# -----------------------------
# GEMINI RECEIPT READER
# -----------------------------
def read_receipt(uploaded_file):
    client = genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )

    prompt = """
    You are an expert bilingual Arabic-English receipt reader.

    Read this receipt carefully. It may be written in Arabic,
    English, or both.

    For EVERY purchased product, extract:
    1. The original product name exactly as printed.
    2. An accurate English translation.
    3. The individual final price.
    4. A suitable category.

    LANGUAGE RULES:
    - If the receipt name is Arabic, preserve it in item_ar
      and translate it into item_en.
    - If the receipt name is English, preserve it in item_en
      and translate it into Arabic in item_ar.
    - Never invent a product name.
    - Keep brand names recognizable.
    - Do not leave both names empty.

    CATEGORY OPTIONS:
    Groceries: Food, drinks, snacks, fruits, vegetables.
    Household: Cleaning products, detergents, tissues,
               kitchen supplies and home supplies.
    Personal Care: Shampoo, soap, skincare, cosmetics,
                   toothpaste and hygiene products.
    Clothing: Clothes, shoes, bags and accessories.
    Electronics: Electronic devices and accessories.
    Transport: Fuel, parking and transport purchases.
    Bills: Utility and service payments.
    Medicine: Medicines and pharmacy health products.
    Other: Items that do not fit the above categories.

    Do not categorize every item as Groceries.
    Choose the most suitable category for each product.

    PRICE RULES:
    - Extract each product's individual final price.
    - Amounts must be numbers.
    - Do not include subtotal, tax, discounts,
      payment amounts or grand total as products.
    - Do not confuse quantities with prices.
    - Do not invent missing prices.

    Return ONLY valid JSON in this structure:

    {
      "store_name": "Store name or Unknown",
      "receipt_date": "YYYY-MM-DD or empty string",
      "currency": "SAR, PKR, USD, AED, EUR, GBP or UNKNOWN",
      "items": [
        {
          "item_ar": "اسم المنتج",
          "item_en": "Product name",
          "amount": 0.00,
          "category": "Household"
        }
      ]
    }
    """

    file_bytes = uploaded_file.getvalue()
    mime_type = uploaded_file.type

    if mime_type == "application/pdf":
        temp_path = None
        remote_file = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".pdf",
                delete=False
            ) as temp:
                temp.write(file_bytes)
                temp_path = temp.name

            remote_file = client.files.upload(file=temp_path)

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[prompt, remote_file],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1
                )
            )

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

            if remote_file is not None:
                try:
                    client.files.delete(name=remote_file.name)
                except Exception:
                    pass
    else:
        image_part = types.Part.from_bytes(
            data=file_bytes,
            mime_type=mime_type
        )

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt, image_part],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1
            )
        )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    result = json.loads(response.text)

    if not isinstance(result.get("items"), list):
        raise ValueError("No valid item list was returned.")

    return result


# -----------------------------
# GEMINI SPENDING ANALYSIS
# -----------------------------
def generate_spending_analysis(summary):
    client = genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )

    prompt = f"""
    You are a helpful and practical household spending analyst.

    Analyse the following household spending summary:

    {json.dumps(summary, ensure_ascii=False, indent=2)}

    Your tasks:
    1. Explain the most important spending patterns.
    2. Compare actual spending with the supplied budgets.
    3. Identify categories that exceeded their budgets.
    4. Explain which products contribute most to spending.
    5. Suggest realistic ways to manage household expenses.
    6. Highlight repeated purchases only when relevant.

    IMPORTANT RULES:
    - Never assume that expensive means unnecessary.
    - Use budget comparisons only when budget data is supplied.
    - Never call something overspending without a budget
      or a meaningful comparison.
    - Do not invent prices, transactions or spending habits.
    - Do not combine different currencies.
    - Clearly distinguish observations from suggestions.
    - Be practical, friendly and concise.
    - Use the same language as the supplied language field.
    - Mention when the available data is limited.
    - Do not claim that a purchase is unnecessary without evidence.

    Format your response with clear headings and bullet points.
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.3)
    )

    if not response.text:
        raise ValueError("Gemini returned an empty analysis.")

    return response.text


# -----------------------------
# MANUAL EXPENSE ENTRY
# -----------------------------
st.header(T["add"])

with st.form("expense_form", clear_on_submit=True):
    col1, col2 = st.columns(2)

    with col1:
        item_ar = st.text_input(T["arabic_name"])
        amount = st.number_input(
            T["amount"],
            min_value=0.01,
            step=1.0
        )
        currency = st.selectbox(T["currency"], CURRENCIES)

    with col2:
        item_en = st.text_input(T["english_name"])
        category_display = st.selectbox(
            T["category"],
            DISPLAY_CATEGORIES
        )
        expense_date = st.date_input(
            T["date"],
            value=date.today()
        )

    submitted = st.form_submit_button(T["save"])

    if submitted:
        if item_ar.strip() or item_en.strip():
            try:
                add_expense(
                    item_ar.strip(),
                    item_en.strip(),
                    amount,
                    currency,
                    category_from_display(category_display),
                    expense_date
                )
                st.success(T["saved"])
                st.rerun()
            except Exception as error:
                st.error("Could not save this expense.")
                st.caption(str(error))
        else:
            st.warning(T["enter_item"])


# -----------------------------
# AI RECEIPT SCANNER
# -----------------------------
st.divider()
st.header(T["scanner"])
st.write(T["scanner_help"])

uploaded_file = st.file_uploader(
    T["choose"],
    type=["jpg", "jpeg", "png", "pdf"]
)

if uploaded_file is not None:
    st.caption(uploaded_file.name)

    if uploaded_file.size > 15 * 1024 * 1024:
        st.error(T["file_size"])
    else:
        if uploaded_file.type.startswith("image/"):
            st.image(
                uploaded_file,
                caption="Receipt preview",
                use_container_width=True
            )

        if st.button(T["scan"]):
            try:
                with st.spinner(T["reading"]):
                    result = read_receipt(uploaded_file)

                cleaned_items = []

                for entry in result.get("items", []):
                    try:
                        item_ar = str(entry.get("item_ar", "")).strip()
                        item_en = str(entry.get("item_en", "")).strip()
                        price = float(entry.get("amount", 0))
                        category = str(
                            entry.get("category", "Other")
                        ).strip()

                        if category not in CATEGORIES:
                            category = "Other"

                        if (item_ar or item_en) and price > 0:
                            cleaned_items.append({
                                T["arabic_col"]: item_ar,
                                T["english_col"]: item_en,
                                T["amount_col"]: price,
                                T["category_col"]: display_category(category)
                            })
                    except (ValueError, TypeError):
                        continue

                if not cleaned_items:
                    st.warning(T["not_found"])
                else:
                    st.session_state.pop("receipt_editor", None)
                    st.session_state["receipt_items"] = pd.DataFrame(
                        cleaned_items
                    )
                    st.session_state["receipt_store"] = result.get(
                        "store_name", "Unknown"
                    )
                    st.session_state["receipt_date"] = result.get(
                        "receipt_date", ""
                    )

                    extracted_currency = str(
                        result.get("currency", "SAR")
                    ).upper()

                    st.session_state["receipt_currency"] = (
                        extracted_currency
                        if extracted_currency in CURRENCIES
                        else "SAR"
                    )

                    st.success(
                        f'{T["found"]} {len(cleaned_items)} {T["products"]}'
                    )
            except Exception as error:
                st.error(T["failed"])
                st.caption(str(error))


# -----------------------------
# REVIEW RECEIPT
# -----------------------------
if "receipt_items" in st.session_state:
    st.divider()
    st.subheader(T["review"])
    st.write(T["review_help"])

    st.write(
        f'**{T["store"]}:** '
        f'{st.session_state.get("receipt_store", "Unknown")}'
    )

    default_date = date.today()

    try:
        parsed_date = pd.to_datetime(
            st.session_state.get("receipt_date", ""),
            errors="coerce"
        )
        if pd.notna(parsed_date):
            default_date = parsed_date.date()
    except Exception:
        pass

    receipt_date = st.date_input(
        T["receipt_date"],
        value=default_date,
        key="review_receipt_date"
    )

    receipt_currency = st.selectbox(
        T["receipt_currency"],
        CURRENCIES,
        index=CURRENCIES.index(
            st.session_state.get("receipt_currency", "SAR")
        ),
        key="review_receipt_currency"
    )

    edited_items = st.data_editor(
        st.session_state["receipt_items"],
        num_rows="dynamic",
        use_container_width=True,
        key="receipt_editor",
        column_config={
            T["arabic_col"]: st.column_config.TextColumn(
                T["arabic_col"]
            ),
            T["english_col"]: st.column_config.TextColumn(
                T["english_col"]
            ),
            T["amount_col"]: st.column_config.NumberColumn(
                T["amount_col"],
                min_value=0.01,
                format="%.2f"
            ),
            T["category_col"]: st.column_config.SelectboxColumn(
                T["category_col"],
                options=DISPLAY_CATEGORIES
            )
        }
    )

    st.caption(T["check"])

    if st.button(T["confirm"]):
        saved_count = 0

        try:
            for _, row in edited_items.iterrows():
                name_ar = str(row[T["arabic_col"]]).strip()
                name_en = str(row[T["english_col"]]).strip()

                try:
                    price = float(row[T["amount_col"]])
                except (ValueError, TypeError):
                    continue

                category = category_from_display(
                    str(row[T["category_col"]])
                )

                if (name_ar or name_en) and price > 0:
                    add_expense(
                        name_ar,
                        name_en,
                        price,
                        receipt_currency,
                        category,
                        receipt_date
                    )
                    saved_count += 1

            if saved_count > 0:
                del st.session_state["receipt_items"]
                st.session_state.pop("receipt_editor", None)

                st.success(
                    f'{T["saved_count"]} {saved_count} {T["expenses"]}'
                )
                st.rerun()
            else:
                st.warning(T["no_valid"])

        except Exception as error:
            st.error("There was a problem saving the receipt.")
            st.caption(str(error))


# -----------------------------
# LOAD EXPENSES
# -----------------------------
st.divider()
st.header(T["dashboard"])

try:
    df = get_expenses()
except Exception as error:
    st.error("Could not load your expenses from Supabase.")
    st.caption(str(error))
    st.stop()


if df.empty:
    st.info(T["empty"])

else:
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["expense_date"] = pd.to_datetime(
        df["expense_date"],
        errors="coerce"
    )

    df = df.dropna(subset=["amount", "expense_date"])

    if not df.empty:
        if language == "Arabic":
            df["display_item"] = (
                df["item_ar"].fillna("").replace("", pd.NA)
                .fillna(df["item_en"])
                .fillna(df["item"])
            )
        else:
            df["display_item"] = (
                df["item_en"].fillna("").replace("", pd.NA)
                .fillna(df["item_ar"])
                .fillna(df["item"])
            )

        df["display_item"] = df["display_item"].fillna("Unknown")

        currencies = sorted(df["currency"].dropna().unique())

        # -----------------------------
        # MONTHLY CATEGORY BUDGETS
        # -----------------------------
        st.divider()
        st.header(T["budget_title"])
        st.caption(T["budget_help"])
        st.caption(T["budget_month_note"])

        budget_month_input = st.date_input(
            T["budget_month"],
            value=date.today().replace(day=1),
            key="budget_month_picker"
        )

        budget_month = budget_month_input.replace(day=1)

        # Load saved budgets for the selected month
        try:
            budgets_df = get_budgets(budget_month)
        except Exception as error:
            st.error("Could not load budgets from Supabase.")
            st.caption(str(error))
            budgets_df = pd.DataFrame()

        # Budget entry form
        st.subheader(T["budget_set"])

        with st.form("budget_form", clear_on_submit=True):
            budget_col1, budget_col2 = st.columns(2)

            with budget_col1:
                budget_category_display = st.selectbox(
                    T["budget_category"],
                    DISPLAY_CATEGORIES
                )

                budget_currency = st.selectbox(
                    T["budget_currency"],
                    CURRENCIES,
                    index=CURRENCIES.index("SAR")
                )

            with budget_col2:
                budget_amount = st.number_input(
                    T["budget_amount"],
                    min_value=0.0,
                    step=50.0,
                    format="%.2f"
                )

            budget_submitted = st.form_submit_button(T["budget_save"])

            if budget_submitted:
                if budget_amount > 0:
                    try:
                        save_budget(
                            budget_month,
                            category_from_display(
                                budget_category_display
                            ),
                            budget_currency,
                            budget_amount
                        )
                        st.success(T["budget_saved"])
                        st.rerun()
                    except Exception as error:
                        st.error("Could not save this budget.")
                        st.caption(str(error))
                else:
                    st.warning(T["budget_invalid"])

        st.divider()
        st.subheader(T["budget_status"])

        if budgets_df.empty:
            st.info(T["budget_no_data"])

        else:
            budget_records = budgets_df.to_dict(orient="records")

            for budget in budget_records:
                category = budget["category"]
                curr = budget["currency"]
                limit = float(budget["budget_amount"])

                month_expenses = df[
                    (df["expense_date"].dt.year == budget_month.year) &
                    (df["expense_date"].dt.month == budget_month.month) &
                    (df["category"] == category) &
                    (df["currency"] == curr)
                ]

                spent = float(month_expenses["amount"].sum())
                remaining = limit - spent
                percentage = (spent / limit) if limit > 0 else 0

                st.markdown(
                    f"**{display_category(category)} — {curr}**"
                )

                metric1, metric2, metric3 = st.columns(3)

                metric1.metric(
                    T["budget_spent"],
                    f"{spent:,.2f} {curr}"
                )

                metric2.metric(
                    T["budget_limit"],
                    f"{limit:,.2f} {curr}"
                )

                metric3.metric(
                    T["budget_left"] if remaining >= 0 else T["budget_over"],
                    f"{abs(remaining):,.2f} {curr}"
                )

                if percentage > 1:
                    st.progress(1.0)
                    st.error(
                        f'⚠️ {T["budget_warning"]} '
                        f'**{display_category(category)}**. '
                        f'{percentage * 100:.1f}% {T["budget_used"]}.'
                    )
                else:
                    st.progress(max(0.0, percentage))
                    st.success(
                        f'{T["budget_ok"]}: {percentage * 100:.1f}% '
                        f'{T["budget_used"]}.'
                    )

                if spent == 0:
                    st.caption(T["budget_no_expenses"])

                if st.button(
                    T["budget_delete"],
                    key=f'delete_budget_{budget["id"]}'
                ):
                    try:
                        delete_budget(budget["id"])
                        st.success(T["budget_deleted"])
                        st.rerun()
                    except Exception as error:
                        st.error("Could not delete this budget.")
                        st.caption(str(error))

                st.divider()

        # -----------------------------
        # SMART SPENDING INSIGHTS
        # -----------------------------
        st.header(T["insights"])
        st.caption(T["insights_help"])

        period_choice = st.selectbox(
            T["period"],
            [T["all_time"], T["custom"]],
            key="insights_period"
        )

        if period_choice == T["custom"]:
            min_date = df["expense_date"].min().date()
            max_date = df["expense_date"].max().date()

            date_col1, date_col2 = st.columns(2)

            with date_col1:
                start_date = st.date_input(
                    T["start_date"],
                    value=min_date,
                    min_value=min_date,
                    max_value=max_date,
                    key="insights_start"
                )

            with date_col2:
                end_date = st.date_input(
                    T["end_date"],
                    value=max_date,
                    min_value=min_date,
                    max_value=max_date,
                    key="insights_end"
                )

            if start_date > end_date:
                st.warning("Start date cannot be after end date.")
                insight_df = df.iloc[0:0].copy()
            else:
                insight_df = df[
                    (df["expense_date"].dt.date >= start_date) &
                    (df["expense_date"].dt.date <= end_date)
                ].copy()
        else:
            insight_df = df.copy()

        st.caption(T["currency_note"])

        if insight_df.empty:
            st.info(T["no_insights"])

        else:
            # Highest spending category
            st.subheader(T["insight_category"])

            category_data = (
                insight_df.dropna(subset=["category"])
                .groupby(["currency", "category"], as_index=False)["amount"]
                .sum()
            )

            if category_data.empty:
                st.info(T["no_category"])
            else:
                for curr in sorted(category_data["currency"].unique()):
                    curr_categories = category_data[
                        category_data["currency"] == curr
                    ].sort_values("amount", ascending=False)

                    total_for_currency = curr_categories["amount"].sum()
                    top_category = curr_categories.iloc[0]

                    share = (
                        top_category["amount"] / total_for_currency * 100
                        if total_for_currency > 0 else 0
                    )

                    st.metric(
                        f'{display_category(top_category["category"])} ({curr})',
                        f'{top_category["amount"]:,.2f} {curr}',
                        f'{share:.1f}% {T["share"]}'
                    )

            st.divider()

            # Top 5 products
            st.subheader(T["insight_products"])

            product_data = (
                insight_df.groupby(
                    ["currency", "display_item"],
                    as_index=False
                )
                .agg(
                    amount=("amount", "sum"),
                    count=("id", "count")
                )
            )

            if product_data.empty:
                st.info(T["no_products"])
            else:
                for curr in sorted(product_data["currency"].unique()):
                    st.markdown(f"**{curr}**")

                    top_products = (
                        product_data[
                            product_data["currency"] == curr
                        ]
                        .sort_values("amount", ascending=False)
                        .head(5)
                        .rename(
                            columns={
                                "display_item": T["product_col"],
                                "amount": T["spent_col"],
                                "count": T["count_col"]
                            }
                        )
                    )

                    top_products[T["spent_col"]] = (
                        top_products[T["spent_col"]]
                        .map(lambda x: f"{x:,.2f} {curr}")
                    )

                    st.dataframe(
                        top_products[
                            [
                                T["product_col"],
                                T["spent_col"],
                                T["count_col"]
                            ]
                        ],
                        use_container_width=True,
                        hide_index=True
                    )

            st.divider()

            # Frequently purchased products
            st.subheader(T["insight_frequent"])

            frequent_data = (
                insight_df.groupby(
                    ["currency", "display_item"],
                    as_index=False
                )
                .agg(
                    count=("id", "count"),
                    amount=("amount", "sum")
                )
            )

            frequent_data = frequent_data[
                frequent_data["count"] >= 2
            ].sort_values(
                ["currency", "count"],
                ascending=[True, False]
            )

            if frequent_data.empty:
                st.info(T["no_frequent"])
            else:
                for curr in sorted(frequent_data["currency"].unique()):
                    st.markdown(f"**{curr}**")

                    frequent_currency = frequent_data[
                        frequent_data["currency"] == curr
                    ].copy()

                    frequent_currency = frequent_currency.rename(
                        columns={
                            "display_item": T["product_col"],
                            "count": T["count_col"],
                            "amount": T["spent_col"]
                        }
                    )

                    frequent_currency[T["spent_col"]] = (
                        frequent_currency[T["spent_col"]]
                        .map(lambda x: f"{x:,.2f} {curr}")
                    )

                    st.dataframe(
                        frequent_currency[
                            [
                                T["product_col"],
                                T["count_col"],
                                T["spent_col"]
                            ]
                        ],
                        use_container_width=True,
                        hide_index=True
                    )

            st.divider()

            # Spending observations
            st.subheader(T["insight_alerts"])
            observations_found = False

            if not category_data.empty:
                for curr in sorted(category_data["currency"].unique()):
                    curr_categories = category_data[
                        category_data["currency"] == curr
                    ].sort_values("amount", ascending=False)

                    total_spending = curr_categories["amount"].sum()

                    if total_spending > 0:
                        top_category = curr_categories.iloc[0]
                        share = (
                            top_category["amount"] /
                            total_spending * 100
                        )

                        if share >= 50:
                            observations_found = True
                            st.info(
                                f'📌 {T["concentration"]} '
                                f'**{display_category(top_category["category"])}** '
                                f'({curr}). {T["concentration_detail"]} '
                                f'**{share:.1f}%** {T["share"]}.'
                            )

            repeated_products = frequent_data[
                frequent_data["count"] >= 3
            ]

            for _, product in repeated_products.iterrows():
                observations_found = True
                st.info(
                    f'🔁 {T["repeat_alert"]} '
                    f'**{product["display_item"]}** '
                    f'{product["count"]} {T["times"]}. '
                    f'{T["repeat_detail"]} '
                    f'({product["currency"]})'
                )

            if not observations_found:
                st.success(T["no_alerts"])

            # -----------------------------
            # GEMINI SPENDING EXPLANATION
            # -----------------------------
            st.divider()
            st.subheader(T["ai_analysis"])
            st.caption(T["ai_help"])
            st.caption(T["ai_note"])

            if st.button(T["ai_button"], key="gemini_analysis"):
                category_summary = (
                    category_data
                    .groupby(["currency", "category"])["amount"]
                    .sum()
                    .reset_index()
                    .to_dict(orient="records")
                )

                top_product_summary = (
                    product_data
                    .sort_values("amount", ascending=False)
                    .groupby("currency")
                    .head(5)
                    .to_dict(orient="records")
                )

                frequent_summary = frequent_data.to_dict(
                    orient="records"
                )

                # Include budgets for the month selected above
                budget_summary = []

                for budget in budget_records if not budgets_df.empty else []:
                    category = budget["category"]
                    curr = budget["currency"]
                    limit = float(budget["budget_amount"])

                    monthly_expenses = df[
                        (df["expense_date"].dt.year == budget_month.year) &
                        (df["expense_date"].dt.month == budget_month.month) &
                        (df["category"] == category) &
                        (df["currency"] == curr)
                    ]

                    spent = float(monthly_expenses["amount"].sum())

                    budget_summary.append({
                        "month": str(budget_month),
                        "category": category,
                        "currency": curr,
                        "budget": limit,
                        "spent": spent,
                        "remaining": limit - spent,
                        "over_budget": spent > limit
                    })

                analysis_summary = {
                    "language": language,
                    "analysis_period": period_choice,
                    "number_of_expenses": int(len(insight_df)),
                    "category_spending": category_summary,
                    "top_products": top_product_summary,
                    "frequently_purchased_products": frequent_summary,
                    "monthly_budgets": budget_summary
                }

                try:
                    with st.spinner(T["ai_loading"]):
                        explanation = generate_spending_analysis(
                            analysis_summary
                        )

                    st.session_state["gemini_spending_result"] = explanation
                    st.session_state["gemini_spending_language"] = language

                except Exception as error:
                    st.error(T["ai_error"])
                    st.caption(str(error))

            if (
                st.session_state.get("gemini_spending_result")
                and st.session_state.get("gemini_spending_language") == language
            ):
                st.markdown(
                    st.session_state["gemini_spending_result"]
                )

        st.divider()

        # -----------------------------
        # TOTALS
        # -----------------------------
        st.subheader(T["total"])
        metric_cols = st.columns(min(len(currencies), 3))

        for index, curr in enumerate(currencies):
            total = df.loc[
                df["currency"] == curr,
                "amount"
            ].sum()

            with metric_cols[index % len(metric_cols)]:
                st.metric(
                    f'{T["total"]} ({curr})',
                    f"{total:,.2f} {curr}"
                )

        st.divider()

        # -----------------------------
        # SPENDING BY ITEM
        # -----------------------------
        st.subheader(T["items"])

        for curr in currencies:
            currency_df = df[df["currency"] == curr]

            item_totals = (
                currency_df.groupby("display_item", as_index=False)["amount"]
                .sum()
                .sort_values("amount")
            )

            fig = px.bar(
                item_totals,
                x="amount",
                y="display_item",
                orientation="h",
                text="amount",
                color="display_item",
                color_discrete_sequence=PASTEL_COLORS
            )

            fig.update_traces(
                texttemplate="%{text:,.2f}",
                textposition="outside"
            )

            fig.update_layout(
                showlegend=False,
                height=max(300, len(item_totals) * 45),
                plot_bgcolor="white",
                paper_bgcolor="white",
                xaxis_title=T["amount"],
                yaxis_title=""
            )

            st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # -----------------------------
        # CATEGORY BREAKDOWN
        # -----------------------------
        st.subheader(T["category_breakdown"])

        for curr in currencies:
            category_totals = (
                df[df["currency"] == curr]
                .groupby("category", as_index=False)["amount"]
                .sum()
            )

            category_totals["display_category"] = (
                category_totals["category"].apply(display_category)
            )

            if len(category_totals) > 1:
                fig = px.pie(
                    category_totals,
                    names="display_category",
                    values="amount",
                    hole=0.55,
                    color_discrete_sequence=PASTEL_COLORS
                )

                fig.update_traces(
                    textposition="inside",
                    textinfo="label+percent"
                )

                st.plotly_chart(fig, use_container_width=True)

            elif len(category_totals) == 1:
                st.info(
                    f'{T["all_under"]} '
                    f'{display_category(category_totals.iloc[0]["category"])}.'
                )

        st.divider()

        # -----------------------------
        # MONTHLY TREND
        # -----------------------------
        st.subheader(T["monthly"])

        df["month"] = (
            df["expense_date"]
            .dt.to_period("M")
            .astype(str)
        )

        for curr in currencies:
            monthly = (
                df[df["currency"] == curr]
                .groupby("month", as_index=False)["amount"]
                .sum()
                .sort_values("month")
            )

            if len(monthly) >= 2:
                fig = px.line(
                    monthly,
                    x="month",
                    y="amount",
                    markers=True
                )

                fig.update_traces(
                    line=dict(color="#8EAD85", width=3),
                    marker=dict(color="#E8AEB7", size=10)
                )

                fig.update_layout(
                    xaxis_title="",
                    yaxis_title=T["amount"]
                )

                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info(T["trend_info"])

        st.divider()

        # -----------------------------
        # TRANSACTION HISTORY
        # -----------------------------
        st.subheader(T["history"])

        history = df.copy()
        history["expense_date"] = (
            history["expense_date"].dt.strftime("%d %b %Y")
        )
        history["display_category"] = (
            history["category"].apply(display_category)
        )

        history = history.rename(
            columns={
                "display_item": T["item_col"],
                "amount": T["amount_col"],
                "currency": T["currency_col"],
                "display_category": T["category_col"],
                "expense_date": T["date_col"]
            }
        )

        st.dataframe(
            history[
                [
                    T["date_col"],
                    T["item_col"],
                    T["amount_col"],
                    T["currency_col"],
                    T["category_col"]
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

st.divider()
st.caption(T["footer"])
