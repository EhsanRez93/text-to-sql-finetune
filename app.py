import sqlite3

import pandas as pd
import streamlit as st
from openai import APIConnectionError

from ask import write_sql
from shop import DB


def read_table(sql):
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return pd.read_sql_query(sql, conn)
    finally:
        conn.close()


st.title("Ask your database")
st.caption("A small local model writes the SQL. Your data stays on this computer.")

question = st.text_input("Your question", "What are the 3 most sold products in December 2026?")

if st.button("Ask"):
    try:
        sql = write_sql(question)
        st.code(sql, language="sql", wrap_lines=True)
        table = read_table(sql)
        if table.empty:
            st.warning("No results. The SQL may be wrong, so check it or ask in another way.")
        else:
            st.dataframe(table, hide_index=True)
        st.caption("The model can be wrong. Check the SQL before you trust the answer.")
    except APIConnectionError:
        st.error("The model is not running. Start it in terminal 1.")
    except (pd.errors.DatabaseError, TypeError, ValueError):
        st.error("This SQL did not work. Try asking in another way.")

with st.expander("See the data"):
    for table in ["customers", "products", "orders"]:
        st.write(table)
        st.dataframe(read_table(f"SELECT * FROM {table}"), hide_index=True)