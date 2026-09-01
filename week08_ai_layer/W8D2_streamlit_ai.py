from pathlib import Path
import os
import sys
import streamlit as st

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from week08_ai_layer.W8D1_knowledge_base import TitanKnowledgeBase

MAX_QUESTIONS_PER_SESSION = 3

def configure_gemini_key():
    if os.getenv("GEMINI_API_KEY"):
        return
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        api_key = None
    if api_key:
        os.environ["GEMINI_API_KEY"] = api_key

@st.cache_resource
def load_knowledge_base():
    return TitanKnowledgeBase()

def render_ai_analyst():
    configure_gemini_key()
    st.subheader("AI Financial Analyst")
    st.caption(
        "Ask about Titan's historical performance, DCF valuation, "
        "Monte Carlo analysis, sensitivity and valuation drivers."
    )

    if "titan_ai_messages" not in st.session_state:
        st.session_state.titan_ai_messages = []
    if "titan_ai_questions_used" not in st.session_state:
        st.session_state.titan_ai_questions_used = 0

    if st.button("Clear Chat"):
        st.session_state.titan_ai_messages = []
        st.rerun()

    for message in st.session_state.titan_ai_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("route"):
                route_name = message["route"].replace("_", " ").title()
                st.caption(f"Model route: {route_name}")

    if not os.getenv("GEMINI_API_KEY"):
        st.warning("Gemini API key is not configured. AI analysis is unavailable.")
        return

    remaining = MAX_QUESTIONS_PER_SESSION - st.session_state.titan_ai_questions_used
    st.caption(f"AI questions remaining this session: {remaining}")

    if remaining <= 0:
        st.info("AI question limit reached for this session.")
        return

    c1, c2, c3 = st.columns(3)
    suggested_question = None

    if c1.button("Base DCF", width="stretch"):
        suggested_question = "What is Titan's base case DCF valuation?"
    if c2.button("Top Driver", width="stretch"):
        suggested_question = "Which driver has the biggest impact on Titan's valuation?"
    if c3.button("Monte Carlo", width="stretch"):
        suggested_question = "What is the Monte Carlo median valuation?"

    question = suggested_question or st.chat_input("Ask the Titan financial model...")

    if not question:
        return

    st.session_state.titan_ai_messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    kb = load_knowledge_base()
    route = kb.route_question(question)

    if route == "general":
        answer = (
            "I can answer questions about Titan's historical performance, "
            "DCF valuation, Monte Carlo analysis, sensitivity and valuation drivers."
        )
    else:
        with st.spinner("Analyzing Titan model..."):
            answer = kb.answer_question(question)
        st.session_state.titan_ai_questions_used += 1

    with st.chat_message("assistant"):
        st.markdown(answer)
        st.caption(
            f"Model route: {route.replace('_', ' ').title()}"
        )

    st.session_state.titan_ai_messages.append({
        "role": "assistant",
        "content": answer,
        "route": route
    })
if __name__ == "__main__":
    render_ai_analyst()