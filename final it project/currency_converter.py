import streamlit as st
import requests

@st.cache_data(ttl=3600)
def get_available_currencies():
    url = "https://open.er-api.com/v6/latest/USD"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        currencies = list(data.get("rates", {}).keys())
        return sorted(currencies) if currencies else ["USD", "EUR", "GBP", "LKR"]
    except Exception:
        return ["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "INR", "CNY", "LKR", "SGD", "AED"]

@st.cache_data(ttl=60)
def perform_conversion(amount, from_cur, to_cur):
    if from_cur == to_cur:
        return amount
    url = f"https://open.er-api.com/v6/latest/{from_cur}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        rate = data.get('rates', {}).get(to_cur)
        if rate:
            return amount * rate
        return None
    except Exception as e:
        st.error(f"API Error: {e}")
        return None

def render_converter():
    st.title("🇱🇰 Currency Converter")
    st.write("Convert between Sri Lankan Rupees (LKR) and global currencies with live rates.")

    currency_codes = get_available_currencies()

    conversion_mode = st.radio(
        "Select Conversion Direction:",
        ["Other Currency to LKR 🇱🇰", "LKR 🇱🇰 to Other Currency"],
        horizontal=True
    )

    col1, col2 = st.columns(2)

    with col1:
        if "to LKR" in conversion_mode:
            other_cur = st.selectbox("From (Foreign Currency):", [c for c in currency_codes if c != "LKR"],
                                     index=currency_codes.index("USD") if "USD" in currency_codes else 0)
            from_val, to_val = other_cur, "LKR"
        else:
            other_cur = st.selectbox("To (Foreign Currency):", [c for c in currency_codes if c != "LKR"],
                                     index=currency_codes.index("USD") if "USD" in currency_codes else 0)
            from_val, to_val = "LKR", other_cur

    with col2:
        amount = st.number_input(f"Amount in {from_val}", min_value=0.01, value=1.00, step=1.00)

    if st.button("Calculate Conversion", type="primary"):
        with st.spinner("Fetching live rates..."):
            result = perform_conversion(amount, from_val, to_val)
            if result is not None:
                from_symbol = "Rs" if from_val == "LKR" else ""
                to_symbol = "Rs" if to_val == "LKR" else ""
                st.success(f"### **{from_symbol} {amount:,.2f} {from_val}** is equal to **{to_symbol} {result:,.2f} {to_val}**")
            else:
                st.error("⚠️ We hit a snag fetching the exchange rate. Please try again later.")

    st.divider()
    st.caption("Rates provided by ExchangeRate-API. Data updated frequently.")