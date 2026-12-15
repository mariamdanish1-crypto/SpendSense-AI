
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


import streamlit as st
import pandas as pd
from datetime import date


def show_receipt_scanner(
    T,
    CURRENCIES,
    CATEGORIES,
    CATEGORY_AR,
    DISPLAY_CATEGORIES,
    read_receipt,
    display_category,
    category_from_display,
    add_expense
):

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
                            item_ar = str(
                                entry.get("item_ar", "")
                            ).strip()

                            item_en = str(
                                entry.get("item_en", "")
                            ).strip()

                            price = float(
                                entry.get("amount", 0)
                            )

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
                                        category,
                                        st.session_state.get("language", "English"),
                                        CATEGORY_AR
                                    )
                                })

                        except (ValueError, TypeError):
                            continue

                    if not cleaned_items:
                        st.warning(T["not_found"])

                    else:
                        st.session_state.pop(
                            "receipt_editor",
                            None
                        )

                        st.session_state["receipt_items"] = (
                            pd.DataFrame(cleaned_items)
                        )

                        st.session_state["receipt_store"] = (
                            result.get("store_name", "Unknown")
                        )

                        st.session_state["receipt_date"] = (
                            result.get("receipt_date", "")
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
                            f'{T["found"]} '
                            f'{len(cleaned_items)} '
                            f'{T["products"]}'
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
                st.session_state.get(
                    "receipt_currency",
                    "SAR"
                )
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

                    name_ar = str(
                        row[T["arabic_col"]]
                    ).strip()

                    name_en = str(
                        row[T["english_col"]]
                    ).strip()

                    try:
                        price = float(
                            row[T["amount_col"]]
                        )

                    except (ValueError, TypeError):
                        continue

                    category = category_from_display(
                        str(row[T["category_col"]]),
                        CATEGORIES,
                        CATEGORY_AR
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

                    st.session_state.pop(
                        "receipt_editor",
                        None
                    )

                    st.success(
                        f'{T["saved_count"]} '
                        f'{saved_count} '
                        f'{T["expenses"]}'
                    )

                    st.rerun()

                else:
                    st.warning(T["no_valid"])

            except Exception as error:
                st.error(
                    "There was a problem saving the receipt."
                )
                st.caption(str(error))

