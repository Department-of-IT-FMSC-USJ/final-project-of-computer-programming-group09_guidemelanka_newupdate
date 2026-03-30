import streamlit as st
import google.generativeai as genai
from sqlalchemy import create_engine, text
import base64

# --- API & DB CONFIG ---
# ⚠️ Replace with your actual API key, but DO NOT share it publicly!
genai.configure(api_key="AIzaSyDCHCYWgb9VHVcO8-As8CLCUIvAL5Jwvms")
DB_URL = "mysql+mysqlconnector://root:61034398@localhost/guide_me_lanka"
engine = create_engine(DB_URL)


def get_base64_image(image_path):
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode()


def set_bg(image_file):
    try:
        bin_str = get_base64_image(image_file)
        st.markdown(f"""
        <style>
        .stApp {{
            background: linear-gradient(rgba(0,0,0,0.6), rgba(0,0,0,0.6)),
                        url("data:image/jpeg;base64,{bin_str}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        .stChatMessage {{
            background-color: rgba(0,0,0,0.5) !important;
            border-radius: 10px;
            padding: 10px;
        }}
        h1, h2, h3, p {{
            color: white !important;
        }}
        </style>
        """, unsafe_allow_html=True)
    except Exception as e:
        # Show a warning instead of an error so the app doesn't break if the image is missing
        st.warning(f"Could not load background image: {e}")


def get_combined_answer(user_query):
    db_context = ""
    try:
        with engine.connect() as conn:
            # Attractions
            result = conn.execute(
                text("SELECT description FROM attractions WHERE name LIKE :q OR description LIKE :q LIMIT 1"),
                {"q": f"%{user_query}%"}).fetchone()
            if result: db_context += f"Attraction: {result[0]}. "

            # Drivers
            drivers = conn.execute(text(
                "SELECT Name, District, Phone_number, Price_per_day FROM driver WHERE District LIKE :q OR Name LIKE :q LIMIT 3"),
                                   {"q": f"%{user_query}%"}).fetchall()
            if drivers: db_context += "Drivers: " + " | ".join(
                [f"{d[0]} ({d[1]}, Rs.{d[3]}/day, {d[2]})" for d in drivers]) + ". "

            # Guides
            guides = conn.execute(text(
                "SELECT Name, District, Phone_number, Price_per_day FROM guide WHERE District LIKE :q OR Name LIKE :q LIMIT 3"),
                                  {"q": f"%{user_query}%"}).fetchall()
            if guides: db_context += "Guides: " + " | ".join(
                [f"{g[0]} ({g[1]}, Rs.{g[3]}/day, {g[2]})" for g in guides]) + ". "

            # Hotels
            hotels = conn.execute(text(
                "SELECT Name, District, Stars, Phone_number FROM hotel WHERE District LIKE :q OR Name LIKE :q LIMIT 3"),
                                  {"q": f"%{user_query}%"}).fetchall()
            if hotels: db_context += "Hotels: " + " | ".join(
                [f"{h[0]} ({h[2]}⭐, {h[1]}, {h[3]})" for h in hotels]) + ". "

            # Restaurants
            restaurants = conn.execute(text(
                "SELECT Name, District, Phonenumber FROM restaurant WHERE District LIKE :q OR Name LIKE :q LIMIT 5"),
                                       {"q": f"%{user_query}%"}).fetchall()
            if restaurants: db_context += "Restaurants: " + " | ".join(
                [f"{r[0]} ({r[1]}, {r[2]})" for r in restaurants]) + ". "

            # Vehicles
            vehicles = conn.execute(text(
                "SELECT o.Name, o.Phone_number, v.Vehicle_type, v.Price_per_100KM FROM owner o JOIN vehicle v ON o.Id_owner = v.Id_owner WHERE o.District LIKE :q OR v.Vehicle_type LIKE :q LIMIT 3"),
                                    {"q": f"%{user_query}%"}).fetchall()
            if vehicles: db_context += "Vehicles: " + " | ".join(
                [f"{v[2]} (Rs.{v[3]}/100KM, Owner: {v[0]}, {v[1]})" for v in vehicles]) + ". "
    except Exception as e:
        # Print the error to your terminal so you know if the database connection fails
        print(f"Database Query Error: {e}")

    # Using the correct, stable Gemini model
    model = genai.GenerativeModel('gemini-2.5-flash')

    prompt = f"""
    You are Guide Me Lanka travel assistant. 
    Use this database info if available to answer the user: 
    {db_context}

    If there is not enough data in the database info, answer normally using your general knowledge. 
    User: {user_query}
    """

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"AI Error: {e}"


def render_chatbot():
    # Make sure this path exactly matches where your image is saved on your computer
    set_bg(r"D:\it project\chatbot\download.jfif.jpeg")

    st.title("🗺️ Guide Me Lanka Travel Bot")

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat messages from history on app rerun
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # React to user input
    if user_input := st.chat_input("Ask about travel, drivers, hotels, restaurants..."):
        # Display user message in chat message container
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Display assistant response in chat message container
        with st.spinner("Thinking..."):
            reply = get_combined_answer(user_input)

        st.session_state.messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)