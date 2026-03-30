import streamlit as st
from db_config import get_connection

def render_marketplace():
    st.title("Guide Me Lanka Rentals")
    st.write("Find and book everything you need for your Sri Lanka adventure.")

    # --- Sidebar Cart ---
    st.sidebar.subheader("🛒 Your Rental Cart")
    cart = st.session_state.get('cart', [])

    if not cart:
        st.sidebar.info("Your cart is empty.")
    else:
        total = 0
        for i, item in enumerate(cart):
            col1, col2 = st.sidebar.columns([4, 1])
            col1.write(f"⛺ {item['name']} - {item['price']} LKR")
            total += item['price']
            if col2.button("❌", key=f"del_{i}"):
                st.session_state['cart'].pop(i)
                st.rerun()

        st.sidebar.markdown(f"**Total: {total} LKR**")
        if st.sidebar.button("Checkout & Book", use_container_width=True):
            conn = get_connection("travel_marketplace")
            if conn:
                cursor = conn.cursor()
                for item in cart:
                    cursor.execute("INSERT INTO bookings (equipment_id, customer_name) VALUES (%s, %s)",
                                   (item['id'], st.session_state['user_data']['Name']))
                conn.commit()
                conn.close()
                st.session_state['cart'] = []
                st.sidebar.success("✅ Booking successful!")
                st.rerun()

    # --- Main Grid ---
    st.header("📦 Outdoor Stock")
    search = st.text_input("🔍 Search gear...")

    conn = get_connection("travel_marketplace")
    if conn:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT e.*, s.name as seller_name, s.contact_number, s.address FROM equipment e JOIN sellers s ON e.seller_id = s.id"
        if search:
            query += " WHERE e.name LIKE %s OR e.description LIKE %s"
            cursor.execute(query, (f"%{search}%", f"%{search}%"))
        else:
            cursor.execute(query)
        items = cursor.fetchall()
        conn.close()

        if not items:
            st.warning("No equipment found.")
        else:
            cols = st.columns(3)
            for i, item in enumerate(items):
                with cols[i % 3]:
                    with st.container(border=True):
                        st.warning("🖼️ Image not found", icon=None)
                        st.subheader(f"⛺ {item['name']}")
                        st.write(item['description'])
                        st.write(f"**Price:** {item['price']} LKR / day")
                        st.markdown("---")
                        st.write(f"👤 Seller: {item['seller_name']}")
                        st.write(f"📞 Contact: {item['contact_number']}")
                        if st.button("Add to Cart", key=f"add_{item['id']}", use_container_width=True):
                            st.session_state['cart'].append(item)
                            st.rerun()