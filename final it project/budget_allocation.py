import streamlit as st
import pandas as pd
import math
import mysql.connector

# --- 1. Database Connection Helper ---
# Replacing get_connection from db_config with your specific credentials
def get_conn(db_name):
    try:
        return mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="61034398",
            database=db_name
        )
    except Exception as e:
        st.error(f"Failed to connect to database {db_name}: {e}")
        return None

# --- 2. Data Fetching and Display Function ---
def fetch_budget_data(db_name, query, params, title):
    try:
        conn = get_conn(db_name)
        if conn:
            # Pandas reads the SQL query directly into a dataframe
            df = pd.read_sql(query, conn, params=params)
            conn.close()

            st.write(f"### 📍 Suggested {title}")
            if not df.empty:
                # Clean up column names for better display
                df.columns = [col.replace('_', ' ').title() for col in df.columns]
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info(f"No {title.lower()} found in this district within the budget.")
    except Exception as e:
        st.error(f"Database error ({db_name}): {e}")

# --- 3. Main Streamlit App ---
def budget_tool():
    st.set_page_config(page_title="Sri Lanka Travel Planner", layout="wide")
    st.header("📊 Budget Allocation & Travel Plan Finder")

    # 1. Get User Input
    col_input1, col_input2 = st.columns(2)
    with col_input1:
        total_budget = st.number_input("Total Travel Budget (LKR):", min_value=0.0, step=1000.0, value=50000.0)
    with col_input2:
        district = st.text_input("Enter the District you are visiting:", placeholder="e.g. Kandy, Galle").strip()

    col1, col2, col3 = st.columns(3)
    v_choice = col1.selectbox("Rent a vehicle?", ["Yes", "No"])
    # Logic for driver: only show if vehicle is Yes
    d_choice = col2.selectbox("Need a driver?", ["Yes", "No"]) if v_choice == "Yes" else "No"
    g_choice = col3.selectbox("Need a guide?", ["Yes", "No"])

    if st.button("Generate Plan", use_container_width=True):
        if total_budget <= 0:
            st.warning("Please enter a total travel budget greater than 0.")
            return
        if not district:
            st.warning("Please enter a district to filter the results.")
            return

        # --- 4. Manual Budget Allocation (Replaces CSV) ---
        # Logic matches your 2nd code snippet exactly
        if v_choice == "Yes" and d_choice == "Yes" and g_choice == "Yes":
            pcts = {"Hotel": 40, "Food": 20, "Vehicle": 20, "Driver": 10, "Guide": 10}
        elif v_choice == "Yes" and d_choice == "Yes":
            pcts = {"Hotel": 45, "Food": 25, "Vehicle": 20, "Driver": 10}
        elif v_choice == "Yes" and g_choice == "Yes":
            pcts = {"Hotel": 45, "Food": 25, "Vehicle": 20, "Guide": 10}
        elif v_choice == "Yes":
            pcts = {"Hotel": 50, "Food": 25, "Vehicle": 25}
        elif g_choice == "Yes":
            pcts = {"Hotel": 60, "Food": 30, "Guide": 10}
        else:
            pcts = {"Hotel": 60, "Food": 40}

        # Calculate exact amounts
        budgets = {cat: math.floor(total_budget * (p / 100)) for cat, p in pcts.items()}

        # Display Allocation Results
        st.success(f"### 💰 Budget Breakdown for {district}")
        b_cols = st.columns(len(budgets))
        for i, (cat, amount) in enumerate(budgets.items()):
            b_cols[i].metric(label=cat, value=f"Rs. {amount:,}")

        st.markdown("---")

        # --- 5. Database Queries (With District & Budget Filter) ---

        # 1. Hotels (Joined with room prices)
        fetch_budget_data(
            "hotel",
            """SELECT h.Name, h.Address, r.Room_type, hr.Price_per_day
               FROM hotel h 
               JOIN hotel_room hr ON h.Id_hotel = hr.Id_hotel 
               JOIN room r ON hr.Id_room = r.Id_room 
               WHERE h.District = %s AND hr.Price_per_day <= %s""",
            (district, budgets.get("Hotel", 0)),
            "Hotels"
        )

        # 2. Restaurants (Joined with food prices)
        fetch_budget_data(
            "restaurnt",
            """SELECT r.Name, r.Address, f.Food_type, rf.Price_of_a_meal
               FROM restaurant r 
               JOIN restaurant_food rf ON r.Id_restaurant = rf.Id_restaurant 
               JOIN food f ON rf.Id_food = f.Id_food 
               WHERE r.District = %s AND rf.Price_of_a_meal <= %s""",
            (district, budgets.get("Food", 0)),
            "Restaurants"
        )

        # 3. Vehicles (District is in the owner table)
        if "Vehicle" in budgets:
            fetch_budget_data(
                "vehicle_rental",
                """SELECT v.Vehicle_type, v.Price_per_100KM, o.Name AS Owner, o.Phone_number
                   FROM vehicle v 
                   JOIN owner o ON v.Id_owner = o.Id_owner 
                   WHERE o.District = %s AND v.Price_per_100KM <= %s""",
                (district, budgets["Vehicle"]),
                "Vehicles"
            )

        # 4. Drivers
        if "Driver" in budgets:
            fetch_budget_data(
                "driver",
                """SELECT Name, Phone_number, Price_per_day 
                   FROM driver 
                   WHERE District = %s AND Price_per_day <= %s""",
                (district, budgets["Driver"]),
                "Drivers"
            )

        # 5. Guides
        if "Guide" in budgets:
            fetch_budget_data(
                "guide",
                """SELECT Name, Phone_number, Price_per_day 
                   FROM guide 
                   WHERE District = %s AND Price_per_day <= %s""",
                (district, budgets["Guide"]),
                "Guides"
            )
