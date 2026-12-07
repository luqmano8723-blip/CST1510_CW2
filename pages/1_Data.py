"""
pages/1_Data.py - Week 11: view, search, filter and sort data.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login


st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

number_columns = list(df.select_dtypes("number").columns)
if "row_id" in number_columns:
    number_columns.remove("row_id")
if number_columns:
    filter_column = st.selectbox("Optional numeric filter", ["(none)", *number_columns])
    if filter_column != "(none)":
        low = float(df[filter_column].min())
        high = float(df[filter_column].max())
        if low != high:
            chosen = st.slider(filter_column, low, high, (low, high))
            df = df[df[filter_column].between(*chosen)]

sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()
