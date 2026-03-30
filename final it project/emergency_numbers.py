import streamlit as st
import sqlite3
import pandas as pd

def init_db():
    conn = sqlite3.connect("sl_emergency_system.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            service_name TEXT,
            contact_number TEXT,
            description TEXT
        )
    ''')

    cursor.execute("SELECT COUNT(*) FROM contacts")
    if cursor.fetchone()[0] == 0:
        emergency_data = [
            ("Emergency", "Police Emergency Hotline", "118 / 119", "Main nationwide police emergency contact."),
            ("Emergency", "Ambulance (Suwa Seriya)", "1990", "National emergency ambulance service (free island-wide)."),
            ("Emergency", "Ambulance / Fire & Rescue", "110", "Used for urgent rescue or fire situations."),
            ("Emergency", "Accident Service - National Hospital Colombo", "011-2691111", "For serious medical emergencies."),
            ("Emergency", "Tourist Police Hotline", "011-2421052", "Help for tourists, safety or complaints."),
            ("Emergency", "Government Information Centre", "1919", "Public service assistance hotline."),
            ("Emergency", "Emergency Police Mobile Squad", "011-5717171", "Rapid police response unit."),
            ("Embassy", "Indian High Commission", "011-2327587", "Main embassy hotline in Colombo."),
            ("Embassy", "British High Commission", "011-5390639", "Main embassy hotline in Colombo."),
            ("Embassy", "US Embassy", "011-2498500", "Main embassy hotline in Colombo."),
            ("Embassy", "Chinese Embassy", "011-2694491", "Main embassy hotline in Colombo."),
            ("Embassy", "Australian High Commission", "011-2463200", "Main embassy hotline in Colombo."),
            ("Embassy", "Canadian High Commission", "011-5226232", "Main embassy hotline in Colombo.")
        ]
        cursor.executemany('''
            INSERT INTO contacts (category, service_name, contact_number, description) 
            VALUES (?, ?, ?, ?)
        ''', emergency_data)
        conn.commit()
    return conn

def fetch_data(conn, search_query=""):
    query = "SELECT category AS Category, service_name AS 'Service', contact_number AS 'Number', description AS 'Description' FROM contacts"
    if search_query:
        query += f" WHERE service_name LIKE '%{search_query}%' OR description LIKE '%{search_query}%'"
    return pd.read_sql_query(query, conn)

def main():
    conn = init_db()

    st.title("🚨 Sri Lanka Emergency Directory")
    st.markdown("Find immediate assistance for medical, rescue, police, and embassy services.")
    st.divider()

    search_term = st.text_input("🔍 **Quick Search:** Type a service (e.g., 'Ambulance', 'US', 'Fire')")
    df = fetch_data(conn, search_term)

    if search_term:
        st.subheader("Search Results")
        if df.empty:
            st.warning("No services found matching your search.")
        else:
            st.dataframe(df.drop(columns=["Category"]), use_container_width=True, hide_index=True)
    else:
        tab1, tab2 = st.tabs(["🚨 Emergency Numbers", "🌍 Embassy Contacts"])
        with tab1:
            st.subheader("National Emergency Services")
            emergency_df = df[df["Category"] == "Emergency"].drop(columns=["Category"])
            st.dataframe(emergency_df, use_container_width=True, hide_index=True)
        with tab2:
            st.subheader("Embassy Hotlines")
            st.info("⚠️ Most embassies are located in Colombo.")
            embassy_df = df[df["Category"] == "Embassy"].drop(columns=["Category"])
            st.dataframe(embassy_df, use_container_width=True, hide_index=True)

    conn.close()