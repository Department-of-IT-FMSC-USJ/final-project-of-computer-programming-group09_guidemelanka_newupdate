import streamlit as st
from db_config import get_connection
import marketplace
import seller
import choose_service
import budget_allocation
import guide_me_lanka_registration_forms
import emergency_numbers
import chatbot
import trip_planner
import currency_converter

st.set_page_config(page_title="Guide Me Lanka", layout="wide")

# --- Initialize Session State ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'user_type' not in st.session_state:
    st.session_state['user_type'] = None
if 'user_data' not in st.session_state:
    st.session_state['user_data'] = None
if 'cart' not in st.session_state:
    st.session_state['cart'] = []
if 'is_premium' not in st.session_state:
    st.session_state['is_premium'] = False

# --- Login Logic ---
def validate_customer(email, password):
    conn = get_connection("customer")
    if conn:
        cursor = conn.cursor(dictionary=True)
        # Fetching all columns including Is_Premium
        cursor.execute("SELECT * FROM customer WHERE Email=%s AND Password=%s", (email, password))
        user = cursor.fetchone()
        conn.close()
        return user
    return None

def validate_seller(email, password):
    conn = get_connection("travel_marketplace")
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, email FROM sellers WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        conn.close()
        return user
    return None

# --- MAIN APP ROUTING ---
if not st.session_state['logged_in']:
    st.title("🌴 Welcome to Guide Me Lanka")
    col1, col2 = st.columns(2)

    with col1:
        st.info("### 🔐 User Login")
        login_type = st.radio("I am a:", ["Traveler (Customer)", "Service Provider (Seller)"])
        login_email = st.text_input("Email")
        login_password = st.text_input("Password", type="password")

        if st.button("Login", use_container_width=True):
            if login_type == "Traveler (Customer)":
                user = validate_customer(login_email, login_password)
                if user:
                    is_premium = user.get('Is_Premium') == 1
                    st.session_state.update({
                        'logged_in': True,
                        'user_type': 'customer',
                        'user_data': user,
                        'is_premium': is_premium
                    })
                    st.rerun()
                else:
                    st.error("Invalid Customer credentials.")
            else:
                user = validate_seller(login_email, login_password)
                if user:
                    st.session_state.update({'logged_in': True, 'user_type': 'seller', 'user_data': user})
                    st.rerun()
                else:
                    st.error("Invalid Seller credentials.")

    with col2:
        st.success("### 📝 New Registration")
        reg_type = st.selectbox("Register as:", ["Select...", "Customer", "Seller", "Hotel", "Restaurant", "Vehicle Rental", "Driver", "Guide"])
        if reg_type == "Customer":
            guide_me_lanka_registration_forms.reg_customer()
        elif reg_type == "Seller":
            guide_me_lanka_registration_forms.reg_seller()
        elif reg_type == "Hotel":
            guide_me_lanka_registration_forms.reg_hotel()
        elif reg_type == "Restaurant":
            guide_me_lanka_registration_forms.reg_restaurant()
        elif reg_type == "Vehicle Rental":
            guide_me_lanka_registration_forms.reg_vehicle()
        elif reg_type == "Driver":
            guide_me_lanka_registration_forms.reg_driver()
        elif reg_type == "Guide":
            guide_me_lanka_registration_forms.reg_guide()

else:
    # --- DASHBOARDS ---
    user_data = st.session_state['user_data']
    user_name = user_data.get('Name') or user_data.get('name')

    # Premium Badge for Sidebar
    sidebar_title = f"Welcome, {user_name}"
    if st.session_state['user_type'] == 'customer' and st.session_state.get('is_premium'):
        sidebar_title += " 💎"

    st.sidebar.title(sidebar_title)
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.clear()
        st.rerun()
    st.sidebar.markdown("---")

    if st.session_state['user_type'] == 'customer':
        # Base Navigation for all customers
        nav_options = [
            "🛒 Travel Marketplace", "🏨 Hotels", "🍴 Restaurants",
            "🚗 Vehicles", "🚖 Drivers", "🚩 Guides",
            "🗺️ Places", "📊 Budget Tool", "🚨 Emergency Contacts"
        ]

        # Inject Premium features if the user is Premium
        if st.session_state.get('is_premium'):
            nav_options.insert(1, "🤖 AI Travel Bot")
            nav_options.insert(2, "📅 AI Trip Planner")
            nav_options.insert(3, "💱 Currency Converter")

        nav = st.sidebar.radio("Navigation:", nav_options)

        # Navigation Routing
        if nav == "🛒 Travel Marketplace":
            marketplace.render_marketplace()
        elif nav == "🤖 AI Travel Bot":
            chatbot.render_chatbot()
        elif nav == "📅 AI Trip Planner":
            trip_planner.render_planner()
        elif nav == "💱 Currency Converter":
            currency_converter.render_converter()
        elif nav == "🏨 Hotels":
            choose_service.search_service("hotel", "hotel", "Stars")
        elif nav == "🍴 Restaurants":
            choose_service.search_service("restaurnt", "restaurant", "Phonenumber")
        elif nav == "🚗 Vehicles":
            choose_service.search_service("vehicle_rental", "owner", "Phone_number")
        elif nav == "🚖 Drivers":
            choose_service.search_service("driver", "driver", "Phone_number")
        elif nav == "🚩 Guides":
            choose_service.search_service("guide", "guide", "Phone_number")
        elif nav == "🗺️ Places":
            choose_service.search_places()
        elif nav == "📊 Budget Tool":
            budget_allocation.budget_tool()
        elif nav == "🚨 Emergency Contacts":
            emergency_numbers.main()

    elif st.session_state['user_type'] == 'seller':
        seller.seller_dashboard(user_data['id'])