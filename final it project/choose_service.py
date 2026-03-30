import streamlit as st
from db_config import get_connection

def search_service(db_name, table_name, extra_col):
    st.header(f"Find {table_name.title()}s")
    district = st.text_input("Enter District:", key=f"dist_{table_name}")

    if st.button("Search", key=f"btn_{table_name}"):
        conn = get_connection(db_name)
        if conn:
            cursor = conn.cursor(dictionary=True)
            query = f"SELECT Name, Address, {extra_col} FROM {table_name} WHERE District = %s"
            cursor.execute(query, (district,))
            results = cursor.fetchall()
            conn.close()

            if results:
                for r in results:
                    with st.expander(r['Name']):
                        st.write(f"**Address:** {r.get('Address', 'N/A')}")
                        st.write(f"**Detail:** {r[extra_col]}")
            else:
                st.warning(f"No results found in {district}.")


def search_places():
    st.header("Find Places")
    district = st.text_input("Enter District:")

    if st.button("Search Places"):
        # 1. Check if the user actually typed something
        if not district.strip():
            st.warning("Please enter a district to search.")
            return

        conn = get_connection("places")
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)

                # 2. Use LIKE for a more flexible, case-insensitive search
                query = "SELECT Name, Location FROM place WHERE District LIKE %s"
                search_term = f"%{district.strip()}%"

                cursor.execute(query, (search_term,))
                results = cursor.fetchall()

                if results:
                    st.success(f"Found {len(results)} place(s) matching '{district}':")
                    for r in results:
                        st.info(f"📍 **{r['Name']}** - {r['Location']}")
                else:
                    st.warning(f"No places found for district: {district}")

            except Exception as e:
                # 3. Handle any unexpected database errors
                st.error(f"Database Error: {e}")

            finally:
                # Safely close the cursor and connection
                if 'cursor' in locals():
                    cursor.close()
                conn.close()