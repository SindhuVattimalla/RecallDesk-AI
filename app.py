import streamlit as st
import pandas as pd
import time

from database.db import (
    register_user,
    authenticate_user,
    initialize_database,
    get_customers
)

from agents.support_agent import generate_support_reply
from memory_manager import recall_customer


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="RecallDesk AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()


# =====================================================
# CUSTOM DESIGN
# =====================================================

def apply_design():

    st.markdown("""
    <style>

    .stApp {
        background: linear-gradient(
            135deg,
            #f4f7ff,
            #edf2ff
        );
    }

    [data-testid="stSidebar"] {
        background: #101b3d;
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }

    [data-testid="stSidebar"] button {
        background-color: #1b2b55;
        border: 1px solid #344875;
        border-radius: 9px;
        text-align: left;
        margin-bottom: 5px;
    }

    [data-testid="stSidebar"] button:hover {
        background-color: #315bd6;
        border-color: #6e91ff;
    }

    h1, h2, h3 {
        color: #14234b;
    }

    div[data-testid="stMetric"] {
        background: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e0e7ff;
        box-shadow: 0 3px 12px rgba(20, 35, 75, 0.06);
    }

    div.stButton > button {
        border-radius: 9px;
        font-weight: 600;
    }

    div.stButton > button[kind="primary"] {
        background-color: #315bd6;
        border-color: #315bd6;
        color: white;
    }

    div[data-testid="stForm"] {
        background: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e0e7ff;
    }

    </style>
    """, unsafe_allow_html=True)


apply_design()


# =====================================================
# SESSION STATE
# =====================================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user" not in st.session_state:
    st.session_state.user = None

if "active_page" not in st.session_state:
    st.session_state.active_page = "Overview"

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# =====================================================
# AUTHENTICATION PAGE
# =====================================================

def show_auth():

    st.markdown(
        "<h1 style='text-align:center;'>🧠 RecallDesk AI</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>"
        "Your AI Support Agent That Never Forgets"
        "</p>",
        unsafe_allow_html=True
    )

    st.write("")

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        login_tab, register_tab = st.tabs(
            ["Login", "Create Account"]
        )

        # ---------------- LOGIN ----------------

        with login_tab:

            st.subheader("Welcome Back")

            with st.form("login_form"):

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password"
                )

                login_button = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

            if login_button:

                if not email or not password:
                    st.warning("Please enter your email and password.")

                else:

                    try:
                        user = authenticate_user(
                            email.strip(),
                            password
                        )

                        if user:

                            st.session_state.authenticated = True
                            st.session_state.user = user
                            st.session_state.active_page = "Overview"
                            st.session_state.chat_history = []

                            st.success("Login successful!")

                            time.sleep(0.5)
                            st.rerun()

                        else:
                            st.error("Invalid email or password.")

                    except Exception as error:
                        st.error(f"Login failed: {error}")

        # ---------------- REGISTRATION ----------------

        with register_tab:

            st.subheader("Create Your Account")

            with st.form("register_form"):

                full_name = st.text_input(
                    "Full Name",
                    placeholder="Enter your full name"
                )

                new_email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email"
                )

                new_password = st.text_input(
                    "Password",
                    type="password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                register_button = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

            if register_button:

                if not full_name or not new_email or not new_password:
                    st.warning("Please fill in all the fields.")

                elif new_password != confirm_password:
                    st.error("Passwords do not match.")

                elif len(new_password) < 6:
                    st.warning(
                        "Password must contain at least 6 characters."
                    )

                else:

                    try:
                        register_user(
                            full_name.strip(),
                            new_email.strip(),
                            new_password
                        )

                        st.success(
                            "Account created successfully! Please log in."
                        )

                    except Exception as error:
                        st.error(
                            f"Registration failed: {error}"
                        )


# =====================================================
# CUSTOMER DATA
# =====================================================

def load_customers():

    try:
        customers = get_customers()

        if customers is None:
            return pd.DataFrame()

        if isinstance(customers, pd.DataFrame):
            return customers

        return pd.DataFrame(customers)

    except Exception as error:
        st.error(f"Could not load customers: {error}")
        return pd.DataFrame()


# =====================================================
# OVERVIEW PAGE
# =====================================================

def show_overview():

    user = st.session_state.user

    st.title("Welcome back! 👋")

    st.write(
        f"Hello **{user.get('name', 'User')}**, "
        "welcome to your intelligent customer support workspace."
    )

    customers = load_customers()

    total_customers = len(customers)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Customers",
            total_customers
        )

    with col2:
        st.metric(
            "Account Status",
            "Active"
        )

    with col3:
        st.metric(
            "AI Assistant",
            "Ready"
        )

    st.divider()

    st.subheader("Your Workspace")

    first, second = st.columns(2)

    with first:

        st.markdown("### 🤖 AI Support")

        st.write(
            "Generate intelligent customer support replies "
            "using Groq and customer memory."
        )

        if st.button(
            "Open AI Support",
            use_container_width=True
        ):
            st.session_state.active_page = "AI Support"
            st.rerun()

    with second:

        st.markdown("### 🧠 Memory Center")

        st.write(
            "Retrieve previous customer conversations "
            "and relevant stored memories."
        )

        if st.button(
            "Open Memory Center",
            use_container_width=True
        ):
            st.session_state.active_page = "Memory Center"
            st.rerun()

    st.divider()

    st.subheader("Recent Customers")

    if not customers.empty:
        st.dataframe(
            customers.head(5),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No customer records are available yet.")


# =====================================================
# AI SUPPORT PAGE
# =====================================================

def show_ai_support():

    user = st.session_state.user

    customer_id = user.get("customer_id")

    st.title("🤖 AI Customer Support")

    st.write(
        "Ask a customer support question. "
        "RecallDesk AI will check relevant customer memories "
        "before generating a response."
    )

    st.info(
        f"Customer ID: {customer_id}"
    )

    st.divider()

    st.subheader("Customer Message")

    customer_message = st.text_area(
        "Enter the customer's question",
        placeholder=(
            "Example: My order has not arrived yet. "
            "Can you help me?"
        ),
        height=130,
        key="support_message"
    )

    if st.button(
        "Generate AI Reply",
        type="primary",
        use_container_width=True
    ):

        if not customer_message.strip():

            st.warning("Please enter a customer message.")

        elif not customer_id:

            st.error("Customer ID is missing from your account.")

        else:

            with st.spinner(
                "RecallDesk AI is checking customer memories..."
            ):

                try:

                    # IMPORTANT:
                    # Pass BOTH customer_id and customer_message.
                    reply = generate_support_reply(
                        customer_id,
                        customer_message.strip()
                    )

                    st.session_state.chat_history.append({
                        "question": customer_message.strip(),
                        "reply": reply
                    })

                    st.success("AI reply generated successfully!")

                except Exception as error:

                    st.error(
                        f"Could not run the support agent: {error}"
                    )

    # ---------------- DISPLAY RESPONSE ----------------

    if st.session_state.chat_history:

        st.divider()
        st.subheader("Conversation")

        for conversation in reversed(
            st.session_state.chat_history
        ):

            with st.chat_message("user"):
                st.write(conversation["question"])

            with st.chat_message("assistant"):
                st.write(conversation["reply"])


# =====================================================
# CUSTOMERS PAGE
# =====================================================

def show_customers():

    st.title("👥 Customer Management")

    st.write(
        "View the customers registered in your RecallDesk AI database."
    )

    customers = load_customers()

    if customers.empty:

        st.info("No customers found.")

    else:

        st.metric(
            "Total Customers",
            len(customers)
        )

        st.dataframe(
            customers,
            use_container_width=True,
            hide_index=True
        )

        csv_data = customers.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Customer CSV",
            data=csv_data,
            file_name="recalldesk_customers.csv",
            mime="text/csv",
            use_container_width=True
        )


# =====================================================
# MEMORY CENTER PAGE
# =====================================================

def show_memory_center():

    user = st.session_state.user

    customer_id = user.get("customer_id")

    st.title("🧠 Memory Center")

    st.write(
        "RecallDesk AI uses customer-specific memories "
        "to provide more useful support."
    )

    st.info(
        f"Viewing memories for Customer ID: {customer_id}"
    )

    memory_question = st.text_input(
        "What would you like to remember?",
        placeholder=(
            "Example: What was my previous order issue?"
        )
    )

    if st.button(
        "Search Customer Memories",
        type="primary"
    ):

        if not memory_question.strip():

            st.warning("Please enter a search question.")

        else:

            with st.spinner("Searching customer memories..."):

                try:

                    memories = recall_customer(
                        customer_id,
                        memory_question.strip()
                    )

                    st.subheader("Retrieved Memories")

                    if not memories:

                        st.info(
                            "No relevant memories were found."
                        )

                    elif isinstance(memories, str):

                        st.write(memories)

                    else:

                        for index, memory in enumerate(
                            memories,
                            start=1
                        ):

                            st.markdown(
                                f"**Memory {index}**"
                            )

                            st.write(str(memory))

                except Exception as error:

                    st.error(
                        f"Could not retrieve memories: {error}"
                    )


# =====================================================
# SETTINGS PAGE
# =====================================================

def show_settings():

    user = st.session_state.user

    st.title("⚙️ Settings")

    st.subheader("Account Information")

    st.text_input(
        "Full Name",
        value=user.get("name", ""),
        disabled=True
    )

    st.text_input(
        "Email Address",
        value=user.get("email", ""),
        disabled=True
    )

    st.text_input(
        "Customer ID",
        value=user.get("customer_id", ""),
        disabled=True
    )

    st.divider()

    st.subheader("Application Information")

    st.write("**Application:** RecallDesk AI")

    st.write("**AI Provider:** Groq")

    st.write("**Memory System:** Hindsight")

    st.write("**Database:** SQLite")

    st.write("**Dashboard:** Streamlit")


# =====================================================
# MAIN DASHBOARD
# =====================================================

def show_dashboard():

    user = st.session_state.user

    # ---------------- SIDEBAR ----------------

    with st.sidebar:

        st.markdown("# 🧠 RecallDesk AI")

        st.caption("Customer Support Workspace")

        st.divider()

        st.write(
            f"Welcome, **{user.get('name', 'User')}**"
        )

        st.caption(
            f"ID: {user.get('customer_id', '')}"
        )

        st.divider()

        pages = [
            ("🏠", "Overview"),
            ("🤖", "AI Support"),
            ("👥", "Customers"),
            ("🧠", "Memory Center"),
            ("⚙️", "Settings")
        ]

        for emoji, page in pages:

            if st.button(
                f"{emoji}  {page}",
                key=f"navigation_{page}",
                use_container_width=True,
                type=(
                    "primary"
                    if st.session_state.active_page == page
                    else "secondary"
                )
            ):

                st.session_state.active_page = page
                st.rerun()

        st.divider()

        if st.button(
            "🚪 Logout",
            use_container_width=True
        ):

            st.session_state.authenticated = False
            st.session_state.user = None
            st.session_state.active_page = "Overview"
            st.session_state.chat_history = []

            st.rerun()

    # ---------------- PAGE ROUTING ----------------

    page = st.session_state.active_page

    if page == "Overview":

        show_overview()

    elif page == "AI Support":

        show_ai_support()

    elif page == "Customers":

        show_customers()

    elif page == "Memory Center":

        show_memory_center()

    elif page == "Settings":

        show_settings()


# =====================================================
# APPLICATION ENTRY POINT
# =====================================================

if st.session_state.authenticated:

    show_dashboard()

else:

    show_auth()