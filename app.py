
import streamlit as st
import pandas as pd
from datetime import datetime

from database.db import (
    initialize_database,
    add_customer,
    get_customers
)

from agents.support_agent import generate_support_reply

from hindsight.memory_manager import (
    remember_customer,
    recall_customer
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="RecallDesk AI | Intelligent Support",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# PREMIUM UI DESIGN
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f4f7fc;
}

[data-testid="stSidebar"] {
    background: #101a32;
}

[data-testid="stSidebar"] * {
    color: #f8fafc;
}

[data-testid="stSidebar"] .stRadio label {
    font-weight: 600;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #172554;
    letter-spacing: -1px;
}

.subtitle {
    color: #64748b;
    font-size: 14px;
}

.eyebrow {
    color: #6366f1;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero {
    background: linear-gradient(120deg, #172554, #4338ca);
    padding: 30px;
    border-radius: 18px;
    color: white;
    margin-bottom: 22px;
}

.hero h2 {
    color: white;
    font-size: 28px;
    margin-bottom: 8px;
}

.hero p {
    color: #dbeafe;
    margin-bottom: 0;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2e8f0;
    padding: 18px;
    border-radius: 15px;
    box-shadow: 0 4px 15px rgba(15,23,42,.04);
}

div[data-testid="stMetricLabel"] {
    color: #64748b;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #172554;
    font-weight: 800;
}

div.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 42px;
}

div[data-testid="stChatMessage"] {
    border-radius: 14px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border-radius: 15px;
}

section[data-testid="stMain"] {
    padding-top: 2rem;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# DATABASE AND CUSTOMER
# ==================================================

initialize_database()

add_customer(
    "1001",
    "Sindhu",
    "sindhu28@gmail.com"
)

customers = get_customers()

customer = next(
    (c for c in customers if c[0] == "1001"),
    None
)

if customer is None:
    st.error("Customer profile could not be loaded.")
    st.stop()

customer_id, customer_name, customer_email = customer


# ==================================================
# SESSION STATE
# ==================================================

defaults = {
    "chats": {},
    "pending_message": None,
    "memory_results": [],
    "memory_search_done": False,
    "feedback_done": set(),
    "demo_step": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

if customer_id not in st.session_state.chats:
    st.session_state.chats[customer_id] = []

chat = st.session_state.chats[customer_id]


# ==================================================
# REUSABLE FUNCTIONS
# ==================================================

def navigate(page):
    st.session_state.active_page = page
    st.rerun()


def send_message(message):

    if not message or not message.strip():
        return

    chat_history = st.session_state.chats[customer_id]

    chat_history.append({
        "role": "user",
        "content": message,
        "time": datetime.now().strftime("%H:%M")
    })

    try:

        reply = generate_support_reply(
            customer_id,
            message
        )

        remember_customer(
            customer_id,
            message,
            reply
        )

        chat_history.append({
            "role": "assistant",
            "content": reply,
            "time": datetime.now().strftime("%H:%M")
        })

        st.session_state.last_ai_status = "Success"

    except Exception as error:

        chat_history.append({
            "role": "assistant",
            "content": (
                "I encountered a technical issue while processing "
                "your request. Please try again."
            ),
            "time": datetime.now().strftime("%H:%M")
        })

        st.session_state.last_ai_status = str(error)


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

with st.sidebar:

    st.markdown("# 🧠 RecallDesk")
    st.caption("INTELLIGENT CUSTOMER EXPERIENCE")

    st.divider()

    pages = [
        "📊 Overview",
        "💬 AI Support",
        "🧠 Memory Center",
        "🧪 Memory Test Lab",
        "📈 Analytics",
        "⚙️ System Monitor"
    ]

    if "active_page" not in st.session_state:
        st.session_state.active_page = "📊 Overview"

    selected_page = st.radio(
        "WORKSPACE",
        pages,
        index=pages.index(st.session_state.active_page),
        key="navigation"
    )

    st.session_state.active_page = selected_page

    st.divider()

    st.markdown("### CUSTOMER PROFILE")

    st.markdown("👤 **Sindhu**")
    st.caption("Customer ID: 1001")
    st.caption("sindhu28@gmail.com")

    st.divider()

    st.markdown("### PLATFORM")

    st.markdown("🟢 Application running")
    st.markdown("🧠 Hindsight integration configured")
    st.markdown("🤖 Groq integration configured")

    st.divider()

    st.caption("RECALLDESK AI • HACKATHON EDITION")


# ==================================================
# PAGE HEADER
# ==================================================

page = st.session_state.active_page

st.markdown(
    '<div class="eyebrow">RECALLDESK AI / CUSTOMER INTELLIGENCE</div>',
    unsafe_allow_html=True
)


# ==================================================
# OVERVIEW DASHBOARD
# ==================================================

if page == "📊 Overview":

    st.markdown(
        '<div class="main-title">Welcome to RecallDesk AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Your intelligent support platform '
        'that remembers every customer interaction.</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.markdown("""
    <div class="hero">
        <h2>Support that never forgets. 🧠</h2>
        <p>Powered by persistent memory, AI reasoning and personalized
        customer intelligence.</p>
    </div>
    """, unsafe_allow_html=True)

    user_count = sum(
        1 for item in chat if item["role"] == "user"
    )

    ai_count = sum(
        1 for item in chat if item["role"] == "assistant"
    )

    memory_count = len(
        st.session_state.get("memory_results", [])
    )

    m1, m2, m3, m4 = st.columns(4)

    m1.metric("Customers", "1")
    m2.metric("Customer Queries", user_count)
    m3.metric("AI Responses", ai_count)
    m4.metric("Chat Messages", len(chat))

    st.write("")
    st.divider()

    left, right = st.columns([1.2, 1])

    with left:

        st.markdown("### 👤 Customer 360°")

        with st.container(border=True):

            st.markdown("## Sindhu")

            st.write("**Customer ID:** 1001")
            st.write("**Email:** sindhu28@gmail.com")
            st.write("**Account:** Active")

            st.caption(
                "Customer profile registered in RecallDesk."
            )

    with right:

        st.markdown("### 🧠 Intelligence Engine")

        with st.container(border=True):

            st.success("Hindsight memory integration configured")
            st.success("Groq AI integration configured")
            st.success("SQLite customer database available")

            st.caption(
                "Connection health is verified when a real operation succeeds."
            )

    st.divider()

    st.markdown("### 🚀 Explore the platform")

    q1, q2, q3 = st.columns(3)

    with q1:

        with st.container(border=True):

            st.markdown("### 💬 AI Support")
            st.write("Talk to your personalized AI assistant.")

            if st.button("Open Support", use_container_width=True):
                navigate("💬 AI Support")

    with q2:

        with st.container(border=True):

            st.markdown("### 🧠 Memory Center")
            st.write("Retrieve customer history and preferences.")

            if st.button("Explore Memory", use_container_width=True):
                navigate("🧠 Memory Center")

    with q3:

        with st.container(border=True):

            st.markdown("### 🧪 Memory Test")
            st.write("Demonstrate persistent memory to judges.")

            if st.button("Start Memory Test", use_container_width=True):
                navigate("🧪 Memory Test Lab")

    st.divider()

    st.markdown("### Recent Conversations")

    if chat:

        for item in chat[-4:][::-1]:

            icon = "👤" if item["role"] == "user" else "🤖"

            st.markdown(
                f"{icon} **{item['role'].title()}** · "
                f"{item.get('time', '')}"
            )

            st.write(item["content"])

    else:

        st.info("Your conversation activity will appear here.")


# ==================================================
# AI SUPPORT CHAT
# ==================================================

elif page == "💬 AI Support":

    st.markdown(
        '<div class="main-title">AI Support Workspace</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Personalized conversations '
        'with persistent customer memory.</div>',
        unsafe_allow_html=True
    )

    st.write("")

    c1, c2, c3 = st.columns(3)

    c1.metric("Customer", customer_name)
    c2.metric("Customer ID", customer_id)
    c3.metric("Messages", len(chat))

    st.divider()

    st.markdown("### Conversation")

    if not chat:

        st.info(
            "Welcome Sindhu! Ask anything about your customer support issue."
        )

        st.markdown("**Try a sample question**")

        samples = [
            "My order is delayed.",
            "I prefer email updates. Please remember that.",
            "Can you remember my complaint?"
        ]

        cols = st.columns(3)

        for i, sample in enumerate(samples):

            with cols[i]:

                if st.button(
                    sample,
                    key=f"chat_sample_{i}",
                    use_container_width=True
                ):

                    st.session_state.pending_message = sample
                    st.rerun()

    for item in chat:

        with st.chat_message(item["role"]):

            st.markdown(item["content"])

            if item.get("time"):
                st.caption(item["time"])

    pending = st.session_state.pop("pending_message", None)

    message = st.chat_input(
        "Message RecallDesk AI..."
    )

    if pending or message:

        send_message(pending or message)
        st.rerun()

    st.divider()

    if st.button("🗑️ Clear Visible Chat", use_container_width=True):

        st.session_state.chats[customer_id] = []
        st.rerun()

    st.caption(
        "Clearing the visible chat does not delete Hindsight memories."
    )


# ==================================================
# MEMORY CENTER
# ==================================================

elif page == "🧠 Memory Center":

    st.markdown(
        '<div class="main-title">Persistent Memory Center</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Explore what the AI remembers '
        'about your customer.</div>',
        unsafe_allow_html=True
    )

    st.write("")

    with st.container(border=True):

        st.markdown("### 👤 Active Customer")
        st.write("Sindhu | 1001 | sindhu28@gmail.com")

    query = st.text_input(
        "Search customer memory",
        placeholder="Example: order delay, email preference, previous complaint"
    )

    if st.button("🔍 Search Memories", use_container_width=True):

        try:

            with st.spinner("Retrieving memories from Hindsight..."):

                memories = recall_customer(
                    customer_id,
                    query or "Customer preferences, complaints and previous interactions"
                )

                st.session_state.memory_results = memories
                st.session_state.memory_search_done = True

        except Exception as error:

            st.error(f"Memory retrieval failed: {error}")

    if st.session_state.memory_search_done:

        memories = st.session_state.memory_results

        if memories:

            st.success(f"{len(memories)} memories retrieved")

            for index, memory in enumerate(memories, 1):

                with st.container(border=True):

                    st.markdown(f"### 🧠 Memory {index}")
                    st.write(memory)

        else:

            st.warning("No matching memories were returned.")


# ==================================================
# MEMORY TEST LAB
# ==================================================

elif page == "🧪 Memory Test Lab":

    st.markdown(
        '<div class="main-title">Memory Test Lab</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Demonstrate how RecallDesk '
        'learns, stores and recalls customer context.</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.info(
        "This is the main hackathon demonstration: "
        "teach the AI a preference, then ask it to recall that preference."
    )

    st.markdown("### Step 1 — Teach the AI")

    teaching_message = st.text_input(
        "Enter customer information",
        value="I prefer to receive all order updates by email."
    )

    if st.button("💾 Teach and Remember", use_container_width=True):

        try:

            with st.spinner("Saving information to Hindsight..."):

                remember_customer(
                    customer_id,
                    teaching_message,
                    "Customer information received and saved."
                )

            st.success("Information submitted to Hindsight successfully.")

        except Exception as error:

            st.error(f"Memory storage failed: {error}")

    st.divider()

    st.markdown("### Step 2 — Test the memory")

    test_query = st.text_input(
        "Ask the AI what it remembers",
        value="How does this customer prefer to receive order updates?"
    )

    if st.button("🧠 Recall Customer Information", use_container_width=True):

        try:

            with st.spinner("Searching persistent memory..."):

                results = recall_customer(
                    customer_id,
                    test_query
                )

            if results:

                st.success("Memory recall returned results!")

                for result in results:

                    with st.container(border=True):
                        st.write(result)

            else:

                st.warning("No matching memory was returned.")

        except Exception as error:

            st.error(f"Recall test failed: {error}")

    st.divider()

    st.markdown("### Step 3 — Generate an AI response")

    final_question = st.text_input(
        "Ask a customer support question",
        value="How should you send me updates?"
    )

    if st.button("🤖 Test AI Personalization", use_container_width=True):

        try:

            with st.spinner("Generating personalized response..."):

                answer = generate_support_reply(
                    customer_id,
                    final_question
                )

            st.markdown("### AI Response")

            with st.container(border=True):
                st.write(answer)

        except Exception as error:

            st.error(f"AI test failed: {error}")


# ==================================================
# ANALYTICS
# ==================================================

elif page == "📈 Analytics":

    st.markdown(
        '<div class="main-title">Support Analytics</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Interactive conversation performance '
        'for the current app session.</div>',
        unsafe_allow_html=True
    )

    users = sum(1 for x in chat if x["role"] == "user")
    assistants = sum(1 for x in chat if x["role"] == "assistant")

    a, b, c = st.columns(3)

    a.metric("Customer Messages", users)
    b.metric("AI Messages", assistants)
    c.metric("Total Messages", len(chat))

    st.divider()

    st.markdown("### Message Distribution")

    data = pd.DataFrame({
        "Message Type": ["Customer", "AI Assistant"],
        "Count": [users, assistants]
    })

    st.bar_chart(
        data,
        x="Message Type",
        y="Count"
    )

    st.markdown("### Conversation Breakdown")

    if len(chat):

        for item in chat:

            with st.container(border=True):

                st.write(
                    f"**{item['role'].title()}** · "
                    f"{item.get('time', '')}"
                )

                st.write(item["content"])

    else:

        st.info("Start a conversation to generate analytics.")


# ==================================================
# SYSTEM MONITOR
# ==================================================

elif page == "⚙️ System Monitor":

    st.markdown(
        '<div class="main-title">System Monitor</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Monitor the RecallDesk AI '
        'application components.</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.markdown("### Platform Components")

    components = [
        ("Streamlit UI", "Application interface"),
        ("SQLite", "Customer profile database"),
        ("Hindsight", "Persistent memory service"),
        ("Groq", "AI response generation")
    ]

    for name, description in components:

        with st.container(border=True):

            left, right = st.columns([3, 1])

            left.markdown(f"**{name}**")
            left.caption(description)

            right.write("Configured")

    st.divider()

    st.markdown("### Run Integration Tests")

    if st.button("🔄 Test Hindsight Memory", use_container_width=True):

        try:

            results = recall_customer(
                customer_id,
                "Customer history and preferences"
            )

            st.success(
                f"Hindsight recall completed. "
                f"Returned {len(results)} results."
            )

        except Exception as error:

            st.error(f"Hindsight test failed: {error}")

    if st.button("🔄 Test Groq AI", use_container_width=True):

        try:

            response = generate_support_reply(
                customer_id,
                "Hello. Briefly introduce yourself."
            )

            st.success("AI response generated successfully.")
            st.write(response)

        except Exception as error:

            st.error(f"Groq test failed: {error}")

    st.caption(
        "Use the integration tests to verify actual service operation. "
        "Configured status alone does not guarantee a successful connection."
    )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown(
    "<center style='color:#64748b;'>"
    "🧠 RecallDesk AI | Your AI Support Agent That Never Forgets"
    "<br>Hackathon Demonstration Edition"
    "</center>",
    unsafe_allow_html=True
)
