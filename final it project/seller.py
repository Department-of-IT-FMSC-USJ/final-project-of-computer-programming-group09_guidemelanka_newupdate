import streamlit as st
from db_config import get_connection

def seller_dashboard(seller_id):
    st.header("📦 Manage Your Equipment")

    with st.form("add_item_form", clear_on_submit=True):
        name = st.text_input("Item Name")
        desc = st.text_area("Description")
        price = st.number_input("Price per day (LKR)", min_value=0.0)

        if st.form_submit_button("Add Item"):
            if name and price > 0:
                conn = get_connection("travel_marketplace")
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO equipment (name, price, description, seller_id) VALUES (%s,%s,%s,%s)",
                                   (name, price, desc, seller_id))
                    conn.commit()
                    conn.close()
                    st.success("✅ Item added successfully!")
            else:
                st.error("Name and positive price required.")

    st.subheader("📊 Your Current Stock")
    conn = get_connection("travel_marketplace")
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, price, description FROM equipment WHERE seller_id=%s", (seller_id,))
        stock = cursor.fetchall()
        conn.close()
        if stock:
            st.dataframe(stock, use_container_width=True)
        else:
            st.info("No items in stock yet.")