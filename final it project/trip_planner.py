import streamlit as st
import google.generativeai as genai

# WARNING: Do not share this key publicly. Use st.secrets in production.
API_KEY = "AIzaSyDCHCYWgb9VHVcO8-As8CLCUIvAL5Jwvms"
genai.configure(api_key=API_KEY)


def render_planner():
    st.title("Smart AI Trip Planner - Sri Lanka")
    st.write("Enter your travel details and get a personalized trip plan.")

    location = st.text_input("Travel Destination", placeholder="Example: Anuradhapura")

    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date")
    with col2:
        end_date = st.date_input("End Date")

    people = st.number_input("Number of People", min_value=1, step=1)
    budget = st.number_input("Total Budget (LKR)", min_value=1000)
    departure = st.text_input("Departure Location", placeholder="Example: Colombo")

    interests = st.multiselect(
        "Travel Interests",
        ["Historical Places", "Nature", "Food", "Adventure", "Religious", "Culture"]
    )

    if st.button("Generate Trip Plan"):
        if not location or not departure:
            st.error("Please fill in the destination and departure city.")
        elif not interests:
            st.warning("Please select at least one interest.")
        else:
            with st.spinner("Mapping out your Sri Lankan adventure..."):
                try:
                    # FIXED: Removed 'models/' prefix and updated to the latest standard model
                    model = genai.GenerativeModel('gemini-2.5-flash')

                    prompt = f"""
                    Create a travel plan in Sri Lanka.
                    Destination: {location}
                    Departure city: {departure}
                    Travel dates: {start_date} to {end_date}
                    Number of people: {people}
                    Budget: {budget} LKR
                    Interests: {", ".join(interests)}

                    Provide the following in a clear, formatted way:
                    1. Budget-friendly hotels in {location}
                    2. Highly rated restaurants
                    3. Major tourist attractions
                    4. A suggested daily itinerary
                    5. An estimated cost breakdown in LKR
                    """
                    response = model.generate_content(prompt)
                    st.divider()
                    st.subheader(f"AI Trip Plan for {location}")
                    st.markdown(response.text)
                except Exception as e:
                    st.error(f"Model Error: {e}")
                    st.info("Tip: Check if your API key is valid, and ensure you have updated the google-generativeai library (pip install -U google-generativeai).")