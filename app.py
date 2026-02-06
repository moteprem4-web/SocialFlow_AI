# app.py — Streamlit UI + Auto-Open Platforms

import streamlit as st
import urllib.parse
import webbrowser
from workflow import build_workflow

# --------------------------------
# Page config
# --------------------------------
st.set_page_config(
    page_title="SocialFlow AI",
    page_icon="🚀",
    layout="centered"
)

st.title("🚀 AI Social Media Publisher")
st.caption("Generate → Review → Approve → Publish (Human-in-the-Loop)")

# --------------------------------
# Topic input
# --------------------------------
st.subheader("🧠 Step 1: Enter Topic")
topic = st.text_input(
    "What do you want to post about?",
    placeholder="e.g. AI trends in 2025"
)

# --------------------------------
# Initialize workflow
# --------------------------------
workflow = build_workflow()

# Initialize session state
if "posts" not in st.session_state:
    st.session_state.posts = {
        "twitter": "",
        "linkedin": "",
        "whatsapp": ""
    }

# --------------------------------
# Generate posts
# --------------------------------
if st.button("🚀 Generate Posts", use_container_width=True):
    if not topic:
        st.warning("Please enter a topic.")
    else:
        with st.spinner("Generating platform-specific posts..."):
            # Invoke LangGraph workflow
            result = workflow.invoke({
                "topic": topic,
                "master_post": "",
                "twitter_post": "",
                "linkedin_post": "",
                "whatsapp_post": "",
                "approved": False
            })

            st.session_state.posts = {
                "twitter": result["twitter_post"],
                "linkedin": result["linkedin_post"],
                "whatsapp": result["whatsapp_post"],
            }

# --------------------------------
# Review section
# --------------------------------
st.divider()
st.subheader("📝 Step 2: Review & Edit")

twitter_text = st.text_area(
    "🐦 Twitter Post (auto-filled)",
    st.session_state.posts["twitter"],
    height=120
)
linkedin_text = st.text_area(
    "💼 LinkedIn Post (auto-filled)",
    st.session_state.posts["linkedin"],
    height=160
)
whatsapp_text = st.text_area(
    "💬 WhatsApp Message (auto-filled)",
    st.session_state.posts["whatsapp"],
    height=100
)

# Save edits
st.session_state.posts["twitter"] = twitter_text
st.session_state.posts["linkedin"] = linkedin_text
st.session_state.posts["whatsapp"] = whatsapp_text

# --------------------------------
# Approval & Auto-Open Platforms
# --------------------------------
st.divider()
st.subheader("✅ Step 3: Approve & Open Platforms")

def open_platforms(twitter, linkedin, whatsapp):
    # Encode text
    twitter_encoded = urllib.parse.quote(twitter)
    whatsapp_encoded = urllib.parse.quote(whatsapp)

    # Open Twitter (pre-filled)
    webbrowser.open_new_tab(f"https://twitter.com/intent/tweet?text={twitter_encoded}")

    # Open LinkedIn (manual paste)
    webbrowser.open_new_tab("https://www.linkedin.com/feed/")

    # Open WhatsApp (pre-filled)
    webbrowser.open_new_tab(f"https://wa.me/?text={whatsapp_encoded}")


if st.button("Approve & Auto-Open", use_container_width=True):
    st.success("Approved! Opening platforms in your browser...")
    open_platforms(twitter_text, linkedin_text, whatsapp_text)
