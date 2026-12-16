
import streamlit as st
import pandas as pd
import os

from google import genai
from google.genai import types
from dotenv import load_dotenv

from database import (
    create_tables,
    add_customer,
    add_lead,
    add_order,
    add_followup,
    get_data,
    update_lead_status,
    update_followup_status
)

# Load API key from .env file
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Sales Assistant",
    page_icon="🛒",
    layout="wide"
)

# Create database tables
create_tables()

# Load product catalogue
products = pd.read_csv("products.csv")

# Main heading
st.title("Sales Assistant")
st.write("A simple AI sales assistant for an electronics shop.")

# Sidebar navigation
page = st.sidebar.radio(
    "Select page",
    [
        "Home",
        "Chat with assistant",
        "Customers and leads",
        "Orders",
        "Follow-ups"
    ]
)


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

if page == "Home":

    st.header("Home")

    customers = get_data("SELECT * FROM customers")
    leads = get_data("SELECT * FROM leads")
    orders = get_data("SELECT * FROM orders")

    c1, c2, c3 = st.columns(3)

    c1.metric("Customers", len(customers))
    c2.metric("Leads", len(leads))
    c3.metric("Orders", len(orders))

    sales = orders["amount"].sum() if not orders.empty else 0

    st.metric("Total sales", f"Rs. {sales:,.0f}")

    st.subheader("Products available")

    st.dataframe(
        products,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# AI CHAT PAGE
# --------------------------------------------------

elif page == "Chat with assistant":

    st.header("Chat with AI sales assistant")

    st.write(
        "Ask about products, prices, comparisons or recommendations."
    )

    # Get Gemini API key
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:

        st.error("Gemini API key not found.")

        st.info(
            "Create a .env file in the project folder "
            "and add GEMINI_API_KEY=your_api_key"
        )

    else:

        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Display previous messages
        for msg in st.session_state.messages:

            with st.chat_message(msg["role"]):
                st.write(msg["text"])

        # Get user input
        user_text = st.chat_input("Type your message")

        if user_text:

            # Save user message
            st.session_state.messages.append({
                "role": "user",
                "text": user_text
            })

            # Prepare product catalogue
            catalogue = products[
                ["name", "category", "price", "description"]
            ].to_dict(orient="records")

            # Instructions for Gemini
            system_prompt = f"""
You are SalesPilot, a helpful and polite sales assistant
working for an electronics shop.

Your job is to help customers choose suitable products.

You should:
1. Understand the customer's requirements.
2. Ask questions about budget and intended use when necessary.
3. Recommend suitable products.
4. Compare available products.
5. Explain product features in simple language.
6. Help customers make purchasing decisions.

IMPORTANT RULES:

1. Recommend only products present in the catalogue.
2. Use the exact prices provided in the catalogue.
3. Never invent product names, prices or specifications.
4. Never claim that a product is in stock unless the catalogue
   explicitly provides stock information.
5. Never promise discounts or approve unauthorized discounts.
6. If a customer asks for a discount, offer human assistance.
7. If the required product is unavailable in the catalogue,
   clearly explain that you do not have that information.
8. Keep responses friendly, natural and concise.
9. Do not claim that an order or payment has been completed.
10. If a customer asks to stop follow-up messages,
    acknowledge their request.

PRODUCT CATALOGUE:

{catalogue}
"""

            # Prepare recent conversation history
            conversation = ""

            for msg in st.session_state.messages[-10:]:

                if msg["role"] == "user":
                    conversation += (
                        "\nCustomer: " + msg["text"]
                    )

                else:
                    conversation += (
                        "\nSales Assistant: " + msg["text"]
                    )

            # Send request to Gemini
            try:

                client = genai.Client(api_key=api_key)

                response = client.models.generate_content(

                    model="gemini-3.8-flash",

                    contents=conversation,

                    config=types.GenerateContentConfig(

                        system_instruction=system_prompt,

                        temperature=0.4,

                        max_output_tokens=700
                    )
                )

                reply = response.text

                if not reply:
                    reply = "Sorry, I could not generate a response. Please try again."

            except Exception as error:

                reply = "Gemini connection failed."

                st.error("GEMINI ERROR DETAILS")
                st.exception(error)

                st.session_state.messages.append({
                    "role": "assistant",
                    "text": reply
                })

                st.stop()

            # Save assistant response
            st.session_state.messages.append({
                "role": "assistant",
                "text": reply
            })

            st.rerun()

        # Clear chat button
        if st.button("Clear chat"):

            st.session_state.messages = []

            st.rerun()


# --------------------------------------------------
# CUSTOMERS AND LEADS PAGE
# --------------------------------------------------

elif page == "Customers and leads":

    st.header("Customers and leads")

    with st.form("customer_form"):

        name = st.text_input("Customer name")

        email = st.text_input("Email")

        interest = st.selectbox(
            "Interested in",
            ["Laptop", "Mobile", "Accessories", "Other"]
        )

        budget = st.number_input(
            "Budget in rupees",
            min_value=0,
            value=30000
        )

        submitted = st.form_submit_button("Save customer")

        if submitted:

            if name.strip():

                customer_id = add_customer(name, email)

                add_lead(customer_id, interest, budget)

                st.success(
                    f"Customer saved. Customer ID: {customer_id}"
                )

            else:

                st.error("Please enter customer name.")

    st.subheader("Lead list")

    lead_data = get_data("""
        SELECT
            leads.id,
            customers.name,
            customers.email,
            leads.interest,
            leads.budget,
            leads.status
        FROM leads
        JOIN customers
        ON leads.customer_id = customers.id
    """)

    st.dataframe(
        lead_data,
        use_container_width=True,
        hide_index=True
    )

    if not lead_data.empty:

        lead_id = st.selectbox(
            "Select lead ID",
            lead_data["id"].tolist()
        )

        status = st.selectbox(
            "New status",
            ["New", "Interested", "Converted", "Lost"]
        )

        if st.button("Update lead"):

            update_lead_status(lead_id, status)

            st.success("Lead updated.")

            st.rerun()


# --------------------------------------------------
# ORDERS PAGE
# --------------------------------------------------

elif page == "Orders":

    st.header("Create a demo order")

    st.write(
        "This is a sample order. No real payment is made."
    )

    customers = get_data("SELECT * FROM customers")

    if customers.empty:

        st.info("Add a customer first.")

    else:

        customer_id = st.selectbox(
            "Customer ID",
            customers["id"].tolist()
        )

        product_name = st.selectbox(
            "Select product",
            products["name"].tolist()
        )

        product = products[
            products["name"] == product_name
        ].iloc[0]

        st.write(
            "Price:",
            f"Rs. {product['price']}"
        )

        if st.button("Create demo order"):

            add_order(
                int(customer_id),
                product_name,
                float(product["price"])
            )

            st.success("Demo order saved.")

    st.subheader("Order history")

    order_data = get_data("""
        SELECT
            orders.id,
            customers.name,
            orders.product_name,
            orders.amount,
            orders.order_date
        FROM orders
        JOIN customers
        ON orders.customer_id = customers.id
    """)

    st.dataframe(
        order_data,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# FOLLOW-UP PAGE
# --------------------------------------------------

elif page == "Follow-ups":

    st.header("Follow-up reminders")

    customers = get_data("SELECT * FROM customers")

    if customers.empty:

        st.info("Add a customer first.")

    else:

        with st.form("followup_form"):

            customer_id = st.selectbox(
                "Customer",
                customers["id"].tolist()
            )

            date = st.date_input("Follow-up date")

            note = st.text_input(
                "Note",
                "Ask customer about the product"
            )

            submitted = st.form_submit_button(
                "Save reminder"
            )

            if submitted:

                add_followup(
                    int(customer_id),
                    str(date),
                    note
                )

                st.success("Reminder saved.")

    st.subheader("All reminders")

    followups = get_data("""
        SELECT
            followups.id,
            customers.name,
            followups.followup_date,
            followups.note,
            followups.status
        FROM followups
        JOIN customers
        ON followups.customer_id = customers.id
        ORDER BY followups.followup_date
    """)

    st.dataframe(
        followups,
        use_container_width=True,
        hide_index=True
    )

    if not followups.empty:

        followup_id = st.selectbox(
            "Select reminder ID",
            followups["id"].tolist()
        )

        if st.button("Mark as completed"):

            update_followup_status(
                followup_id,
                "Completed"
            )

            st.success("Reminder updated.")

            st.rerun()


# --------------------------------------------------
# SIDEBAR FOOTER
# --------------------------------------------------

st.sidebar.write("---")

st.sidebar.caption(
    "Sales Assistant | College Project Prototype"
)
