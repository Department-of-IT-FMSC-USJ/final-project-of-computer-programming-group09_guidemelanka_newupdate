import mysql.connector
import streamlit as st

def get_connection(db_name="travel_marketplace"):
    try:
        return mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="61034398",
            database=db_name
        )
    except mysql.connector.Error as err:
        st.error(f"Database Error ({db_name}): {err}")
        return None