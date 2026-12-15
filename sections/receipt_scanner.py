
import streamlit as st
import pandas as pd


def show_receipt_scanner(
    T,
    CURRENCIES,
    CATEGORIES,
    read_receipt,
    display_category
):
    # AI RECEIPT SCANNER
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
                                    T["category_col"]: display_category(
                                        category
                                    )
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
