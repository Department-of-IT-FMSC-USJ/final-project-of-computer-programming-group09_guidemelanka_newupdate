import streamlit as st
from db_config import get_connection


def validate_phone(phone):
    return phone, "Sri Lanka" if phone else (None, None)


def generic_insert(db_name, query, values, success_msg):
    conn = get_connection(db_name)
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute(query, values)
            conn.commit()
            st.success(success_msg)
        except Exception as e:
            st.error(f"Error: {e}")
        finally:
            conn.close()


def reg_customer():
    with st.form("reg_cust"):
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        address = st.text_area("Address")
        country = st.text_input("Country")
        phone = st.text_input("Phone")

        if st.form_submit_button("Register Customer"):
            query = """INSERT INTO customer 
                       (Name, Email, Password, Gender, Address, Country, Contact_number) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            values = (name, email, password, gender, address, country, phone)
            generic_insert("customer", query, values, "Customer registered!")


def reg_seller():
    with st.form("reg_sell"):
        name = st.text_input("Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        address = st.text_area("Address")
        phone = st.text_input("Phone")

        if st.form_submit_button("Register Seller"):
            query = """INSERT INTO sellers 
                       (name, email, password, address, contact_number) 
                       VALUES (%s, %s, %s, %s, %s)"""
            values = (name, email, password, address, phone)
            generic_insert("travel_marketplace", query, values, "Seller registered!")


def reg_hotel():
    st.header("Hotel & Room Registration")

    # Initialize our 'memory' to track if a hotel was just registered
    if 'current_hotel_id' not in st.session_state:
        st.session_state.current_hotel_id = None

    # -------------------------------------------------------------------
    # STEP 1: REGISTER THE HOTEL (Shows only if no hotel is currently selected)
    # -------------------------------------------------------------------
    if st.session_state.current_hotel_id is None:
        with st.form("reg_hotel_form"):
            st.subheader("1. Enter Hotel Details")
            name = st.text_input("Hotel Name")
            address = st.text_area("Address")
            district = st.text_input("District")
            phone = st.text_input("Phone Number")
            stars = st.selectbox("Stars", ["1", "2", "3", "4", "5"])

            if st.form_submit_button("Register Hotel"):
                conn = get_connection("hotel")
                if conn:
                    cursor = conn.cursor()
                    try:
                        # 1. Insert Hotel
                        sql = """INSERT INTO hotel (Name, Address, District, Phone_number, Stars) 
                                 VALUES (%s, %s, %s, %s, %s)"""
                        cursor.execute(sql, (name, address, district, phone, stars))
                        conn.commit()

                        # 2. Get the ID and save it to Streamlit's memory
                        st.session_state.current_hotel_id = cursor.lastrowid
                        st.success(f"Hotel details saved successfully! (Hotel ID: {st.session_state.current_hotel_id})")

                        # 3. Rerun the app to switch to the Room form
                        st.rerun()
                    except Exception as e:
                        st.error(f"Database Error: {e}")
                    finally:
                        conn.close()

    # -------------------------------------------------------------------
    # STEP 2: ADD ROOMS (Shows only AFTER a hotel is registered)
    # -------------------------------------------------------------------
    else:
        st.info(f"Adding rooms for Hotel ID: {st.session_state.current_hotel_id}")

        # clear_on_submit=True empties the text boxes after each room is added!
        with st.form("reg_room_form", clear_on_submit=True):
            st.subheader("2. Enter Room Details")
            room_number = st.text_input("Room Number")
            room_type = st.text_input("Room Type (e.g., Deluxe, Single)")
            availability = st.selectbox("Availability", ["Available", "Occupied", "Maintenance"])
            price_per_day = st.text_input("Price per Day (LKR)")
            bed_type = st.text_input("Bed Type (e.g., Queen, Twin)")

            if st.form_submit_button("Add Room"):
                conn = get_connection("hotel")
                if conn:
                    cursor = conn.cursor()
                    try:
                        # 1. Insert into room table
                        sql_room = "INSERT INTO room (Room_type) VALUES (%s)"
                        cursor.execute(sql_room, (room_type,))
                        conn.commit()
                        id_room = cursor.lastrowid

                        # 2. Insert into hotel_room table linking both IDs
                        sql_hotel_room = """INSERT INTO hotel_room 
                                            (Id_hotel, Id_room, Room_number, Availability, Price_per_day, Bed_type) 
                                            VALUES (%s, %s, %s, %s, %s, %s)"""
                        cursor.execute(sql_hotel_room,
                                       (st.session_state.current_hotel_id, id_room, room_number, availability,
                                        price_per_day, bed_type))
                        conn.commit()

                        st.success(f"Room {room_number} added successfully! (Room ID: {id_room})")
                    except Exception as e:
                        st.error(f"Database Error: {e}")
                    finally:
                        conn.close()

        # -------------------------------------------------------------------
        # STEP 3: FINISH AND RESET
        # -------------------------------------------------------------------
        st.write("---")
        if st.button("Done Adding Rooms (Register a New Hotel)"):
            # Clear the memory so the main hotel form shows up again
            st.session_state.current_hotel_id = None
            st.rerun()


def reg_restaurant():
    st.header("Restaurant & Menu Registration")

    # Initialize our 'memory' to track if a restaurant was just registered
    if 'current_rest_id' not in st.session_state:
        st.session_state.current_rest_id = None

    # -------------------------------------------------------------------
    # STEP 1: REGISTER THE RESTAURANT
    # -------------------------------------------------------------------
    if st.session_state.current_rest_id is None:
        with st.form("reg_rest_form"):
            st.subheader("1. Enter Restaurant Details")
            name = st.text_input("Restaurant Name")
            address = st.text_area("Address")
            district = st.text_input("District")
            phone = st.text_input("Phone Number")

            if st.form_submit_button("Register Restaurant"):
                conn = get_connection("restaurnt")  # Note: matched your spelling 'restaurnt'
                if conn:
                    cursor = conn.cursor()
                    try:
                        # 1. Insert Restaurant
                        sql = """INSERT INTO restaurant (Name, Address, District, Phonenumber) 
                                 VALUES (%s, %s, %s, %s)"""
                        cursor.execute(sql, (name, address, district, phone))
                        conn.commit()

                        # 2. Get the ID and save it to Streamlit's memory
                        st.session_state.current_rest_id = cursor.lastrowid
                        st.success(
                            f"Restaurant details saved successfully! (Restaurant ID: {st.session_state.current_rest_id})")

                        # 3. Rerun the app to switch to the Food form
                        st.rerun()
                    except Exception as e:
                        st.error(f"Database Error: {e}")
                    finally:
                        cursor.close()
                        conn.close()

    # -------------------------------------------------------------------
    # STEP 2: ADD FOOD ITEMS (Shows only AFTER a restaurant is registered)
    # -------------------------------------------------------------------
    else:
        st.info(f"Adding menu items for Restaurant ID: {st.session_state.current_rest_id}")

        # clear_on_submit=True empties the text boxes after each food item is added
        with st.form("reg_food_form", clear_on_submit=True):
            st.subheader("2. Enter Food Details")
            food_number = st.text_input("Food Number (e.g., F01)")
            food_type = st.text_input("Food Type (e.g., Fried Rice, Kottu)")
            price_of_a_meal = st.text_input("Price per Meal (LKR)")

            if st.form_submit_button("Add Food"):
                conn = get_connection("restaurnt")
                if conn:
                    cursor = conn.cursor()
                    try:
                        # 1. Insert into food table
                        sql_food = "INSERT INTO food (Food_type) VALUES (%s)"
                        cursor.execute(sql_food, (food_type,))
                        conn.commit()
                        id_food = cursor.lastrowid

                        # 2. Insert into restaurant_food table linking both IDs
                        sql_rest_food = """INSERT INTO restaurant_food 
                                           (Id_restaurant, Id_food, Food_number, Price_of_a_meal) 
                                           VALUES (%s, %s, %s, %s)"""
                        cursor.execute(sql_rest_food,
                                       (st.session_state.current_rest_id, id_food, food_number, price_of_a_meal))
                        conn.commit()

                        st.success(f"Food item '{food_type}' added successfully! (Food ID: {id_food})")
                    except Exception as e:
                        st.error(f"Database Error: {e}")
                    finally:
                        cursor.close()
                        conn.close()

        # -------------------------------------------------------------------
        # STEP 3: FINISH AND RESET
        # -------------------------------------------------------------------
        st.write("---")
        if st.button("Done Adding Food (Register a New Restaurant)"):
            # Clear the memory so the main restaurant form shows up again
            st.session_state.current_rest_id = None
            st.rerun()


def reg_vehicle():
    st.header("Vehicle Owner & Fleet Registration")

    # Initialize our 'memory' to track if an owner was just registered
    if 'current_owner_id' not in st.session_state:
        st.session_state.current_owner_id = None

    # -------------------------------------------------------------------
    # STEP 1: REGISTER THE OWNER (Shows only if no owner is currently selected)
    # -------------------------------------------------------------------
    if st.session_state.current_owner_id is None:
        with st.form("reg_owner_form"):
            st.subheader("1. Enter Owner Details")
            name = st.text_input("Owner Name")
            address = st.text_area("Address")
            district = st.text_input("District")
            phone = st.text_input("Phone Number")

            if st.form_submit_button("Register Owner"):
                conn = get_connection("vehicle_rental")
                if conn:
                    cursor = conn.cursor()
                    try:
                        # 1. Insert Owner
                        sql = """INSERT INTO owner (Name, Address, District, Phone_number) 
                                 VALUES (%s, %s, %s, %s)"""
                        cursor.execute(sql, (name, address, district, phone))
                        conn.commit()

                        # 2. Get the ID and save it to Streamlit's memory
                        st.session_state.current_owner_id = cursor.lastrowid
                        st.success(f"Owner details saved successfully! (Owner ID: {st.session_state.current_owner_id})")

                        # 3. Rerun the app to switch to the Vehicle form
                        st.rerun()
                    except Exception as e:
                        st.error(f"Database Error: {e}")
                    finally:
                        cursor.close()
                        conn.close()

    # -------------------------------------------------------------------
    # STEP 2: ADD VEHICLES (Shows only AFTER an owner is registered)
    # -------------------------------------------------------------------
    else:
        st.info(f"Adding vehicles for Owner ID: {st.session_state.current_owner_id}")

        # clear_on_submit=True empties the text boxes after each vehicle is added
        with st.form("reg_veh_form", clear_on_submit=True):
            st.subheader("2. Enter Vehicle Details")
            number_plate = st.text_input("Number Plate (e.g., WP CAA-1234)")
            vehicle_type = st.text_input("Vehicle Type (e.g., Car, Van, Tuk Tuk)")
            price_per_100km = st.text_input("Price per 100km (LKR)")

            if st.form_submit_button("Add Vehicle"):
                conn = get_connection("vehicle_rental")
                if conn:
                    cursor = conn.cursor()
                    try:
                        # Insert into vehicle table, linking the saved Owner ID
                        sql1 = """INSERT INTO vehicle 
                                  (Id_owner, Number_plate, Vehicle_type, Price_per_100KM) 
                                  VALUES (%s, %s, %s, %s)"""
                        cursor.execute(sql1,
                                       (st.session_state.current_owner_id, number_plate, vehicle_type, price_per_100km))
                        conn.commit()

                        st.success(f"Vehicle '{number_plate}' added successfully!")
                    except Exception as e:
                        st.error(f"Database Error: {e}")
                    finally:
                        cursor.close()
                        conn.close()

        # -------------------------------------------------------------------
        # STEP 3: FINISH AND RESET
        # -------------------------------------------------------------------
        st.write("---")
        if st.button("Done Adding Vehicles (Register a New Owner)"):
            # Clear the memory so the main owner form shows up again
            st.session_state.current_owner_id = None
            st.rerun()


def reg_driver():
    st.header("Driver Registration")

    with st.form("reg_driver_form", clear_on_submit=True):
        fname = st.text_input("First Name")
        lname = st.text_input("Last Name")
        address = st.text_area("Address")
        district = st.text_input("District")

        # Hardcoded country just like the CLI script, disabled so users can't change it
        country = st.text_input("Country", value="Sri Lanka", disabled=True)

        phone = st.text_input("Phone Number (e.g., +94771234567)")
        price_per_day = st.text_input("Price per Day (LKR)")

        if st.form_submit_button("Register Driver"):
            # 1. Validate the phone number exactly like your CLI script
            valid_phone, detected_country = validate_phone(phone)

            if not valid_phone:
                st.error("Invalid phone number format. Please check and try again.")
            elif not fname or not lname or not address or not district or not price_per_day:
                st.warning("Please fill in all the fields!")
            else:
                # 2. Combine the names
                full_name = f"{fname} {lname}".strip()

                # 3. Insert into the database using your generic_insert function
                query = """INSERT INTO driver 
                           (Name, Address, District, Phone_number, Price_per_day) 
                           VALUES (%s, %s, %s, %s, %s)"""

                values = (full_name, address, district, valid_phone, price_per_day)

                generic_insert("driver", query, values, "Driver registered successfully!")


def reg_guide():
    st.header("Guide Registration")

    with st.form("reg_guide_form", clear_on_submit=True):
        fname = st.text_input("First Name")
        lname = st.text_input("Last Name")
        address = st.text_area("Address")
        district = st.text_input("District")

        # Hardcoded country just like the CLI script, disabled so users can't change it
        country = st.text_input("Country", value="Sri Lanka", disabled=True)

        phone = st.text_input("Phone Number (e.g., +94771234567)")
        price_per_day = st.text_input("Price per Day (LKR)")

        if st.form_submit_button("Register Guide"):
            # 1. Validate the phone number exactly like your CLI script
            valid_phone, detected_country = validate_phone(phone)

            if not valid_phone:
                st.error("Invalid phone number format. Please check and try again.")
            elif not fname or not lname or not address or not district or not price_per_day:
                st.warning("Please fill in all the fields!")
            else:
                # 2. Combine the names
                full_name = f"{fname} {lname}".strip()

                # 3. Insert into the database using your generic_insert function
                # Note: Kept the table name as 'driver' inside the 'guide' db to match your script exactly!
                query = """INSERT INTO driver 
                           (Name, Address, District, Phone_number, Price_per_day) 
                           VALUES (%s, %s, %s, %s, %s)"""

                values = (full_name, address, district, valid_phone, price_per_day)

                generic_insert("guide", query, values, "Guide registered successfully!")