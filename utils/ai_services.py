
import streamlit as st
import json
import tempfile
import os
from google import genai
from google.genai import types

MODEL_NAME = "gemini-3.8-flash"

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
