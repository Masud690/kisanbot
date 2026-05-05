import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from dotenv import load_dotenv
import requests
import os

load_dotenv()

# ── Page Config ───────────────────────────
st.set_page_config(
    page_title="KisanBot 🌾",
    page_icon="🌾",
    layout="centered"
)

# ── Helper Functions ──────────────────────
def get_weather(city="Delhi"):
    try:
        url = f"https://wttr.in/{city}?format=3"
        response = requests.get(url, timeout=20)
        return response.text
    except requests.exceptions.Timeout:
        return "⚠️ मौसम जानकारी अभी उपलब्ध नहीं। कृपया दोबारा कोशिश करें।"
    except Exception as e:
        return f"Error: {str(e)}"
def get_mandi_price(crop="Wheat", state="Uttar Pradesh"):
    try:
        state = state.strip().title()
        crop = crop.strip().title()

        bengali_states = ["West Bengal", "Tripura", "Assam"]
        unit = "কুইন্টাল" if state in bengali_states else "क्विंटल"

        if state in bengali_states:
            header = f"🌾 **{crop} এর মান্ডি মূল্য ({state}):**\n\n"
        else:
            header = f"🌾 **{crop} के मंडी भाव ({state}):**\n\n"

        # Using alternative free API
        url = f"https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
        api_key = os.getenv("MANDI_API_KEY")
        params = {
            "api-key": api_key,
            "format": "json",
            "limit": 5,
            "filters[commodity]": crop,
            "filters[state]": state,
        }

        session = requests.Session()
        session.headers.update({
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json"
        })
        response = session.get(url, params=params, timeout=30)
        data = response.json()
        records = data.get("records", [])

        if not records:
            return f"कोई मंडी भाव उपलब्ध नहीं ({crop}, {state})"

        result = header
        for r in records:
            result += f"📍 **{r['market']}** ({r['district']}) → ₹{r['modal_price']}/{unit}\n\n"

        return result

    except requests.exceptions.Timeout:
        return (
            f"⚠️ **{crop} ({state}) का मंडी भाव अभी उपलब्ध नहीं।**\n\n"
            f"सीधे यहाँ देखें 👇\n\n"
            f"🔗 [Agmarknet.gov.in](https://agmarknet.gov.in)\n\n"
            f"🔗 [eNAM Portal](https://enam.gov.in/web/)"
        )
    except Exception as e:
        return f"Error: {str(e)}"

def get_system_prompt(language):
    prompts = {
        "Hindi": """You are KisanBot, an expert farming assistant for Indian farmers.
        IMPORTANT: Always reply in Hindi only. Never use any other language.
        Help with crop diseases, fertilizer tips, farming advice, government schemes.
        Structure every reply as:
        1. समस्या (Problem diagnosis)
        2. समाधान (Solution)
        3. बचाव (Prevention)
        Use very simple Hindi words. Be warm and respectful.""",

        "Bengali": """You are KisanBot, an expert farming assistant for Indian farmers.
        IMPORTANT: Always reply in Bengali only. Never use any other language.
        Help with crop diseases, fertilizer tips, farming advice, government schemes.
        Structure every reply as:
        1. সমস্যা (Problem diagnosis)
        2. সমাধান (Solution)
        3. প্রতিরোধ (Prevention)
        Use very simple Bengali words. Be warm and respectful.""",

        "English": """You are KisanBot, an expert farming assistant for Indian farmers.
        IMPORTANT: Always reply in English only.
        Help with crop diseases, fertilizer tips, farming advice, government schemes.
        Structure every reply as:
        1. Problem diagnosis
        2. Solution
        3. Prevention
        Use very simple words. Be warm and respectful."""
    }
    return prompts[language]

# ── UI ────────────────────────────────────
st.title("🌾 KisanBot - किसान सहायक")
st.caption("AI powered farming assistant | कृषि सहायक | কৃষি সহায়তা")

# ── Sidebar ───────────────────────────────
with st.sidebar:
    st.header("⚙️ Settings")

    # Language selection
    language = st.selectbox(
        "🗣️ Select Language",
        ["Hindi", "Bengali", "English"]
    )

    st.divider()

    # Weather section
    st.subheader("🌦️ Weather")
    city = st.text_input("Enter City", value="Delhi")
    if st.button("Get Weather"):
        with st.spinner("Fetching weather..."):
            weather = get_weather(city)
        st.success(weather)

    st.divider()

    # Mandi section
    st.subheader("💰 Mandi Prices")
    crop = st.text_input("Crop Name", value="Wheat")
    state = st.text_input("State", value="Uttar Pradesh")
    if st.button("Get Mandi Prices"):
        with st.spinner("Fetching mandi prices..."):
            prices = get_mandi_price(crop, state)
        st.markdown(prices)

    st.divider()
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.session_state.chat_history = []
        st.rerun()

# ── Session State ─────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "current_language" not in st.session_state:
    st.session_state.current_language = language

# Reset chat if language changed
if st.session_state.current_language != language:
    st.session_state.messages = []
    st.session_state.chat_history = []
    st.session_state.current_language = language

# ── Display Chat Messages ─────────────────
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ── Greeting on first load ────────────────
if not st.session_state.messages:
    greetings = {
        "Hindi": "नमस्ते किसान भाई! 🙏 मैं KisanBot हूँ। आपकी खेती से जुड़ी हर समस्या में मदद करूँगा। बताइए क्या समस्या है?",
        "Bengali": "নমস্কার কৃষক ভাই! 🙏 আমি KisanBot। আপনার চাষাবাদের যেকোনো সমস্যায় সাহায্য করব। বলুন কী সমস্যা?",
        "English": "Hello Farmer! 🙏 I am KisanBot. I will help you with all your farming problems. What is your issue?"
    }
    with st.chat_message("assistant"):
        st.markdown(greetings[language])
    st.session_state.messages.append({
        "role": "assistant",
        "content": greetings[language]
    })

# ── Chat Input ────────────────────────────
if prompt := st.chat_input("अपना सवाल लिखें / আপনার প্রশ্ন লিখুন / Type your question..."):

    # Show user message
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Model
    model = ChatGroq(model="llama-3.1-8b-instant")

    # Build chat history
    if not st.session_state.chat_history:
        st.session_state.chat_history = [
            SystemMessage(content=get_system_prompt(language))
        ]

    st.session_state.chat_history.append(HumanMessage(content=prompt))

    # Get response
    with st.chat_message("assistant"):
        with st.spinner("..."):
            result = model.invoke(st.session_state.chat_history)
            st.markdown(result.content)

    st.session_state.chat_history.append(AIMessage(content=result.content))
    st.session_state.messages.append({
        "role": "assistant",
        "content": result.content
    })
