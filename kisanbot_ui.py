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
        response = requests.get(url, timeout=5)
        return response.text
    except:
        return "मौसम जानकारी उपलब्ध नहीं"

def get_mandi_price(crop="Wheat", state="Uttar Pradesh"):
    try:
        # Normalize input
        state = state.strip().title()

        # All Indian states by language
        bengali_states = [
            "West Bengal", "Tripura"
        ]

        hindi_states = [
            "Uttar Pradesh", "Madhya Pradesh", "Bihar", "Rajasthan",
            "Haryana", "Punjab", "Uttarakhand", "Jharkhand",
            "Delhi", "Himachal Pradesh", "Chhattisgarh",
            "Chandigarh", "Jammu And Kashmir", "Jammu & Kashmir"
        ]

        telugu_states = [
            "Andhra Pradesh", "Telangana"
        ]

        tamil_states = [
            "Tamil Nadu"
        ]

        kannada_states = [
            "Karnataka"
        ]

        malayalam_states = [
            "Kerala"
        ]

        marathi_states = [
            "Maharashtra", "Goa"
        ]

        gujarati_states = [
            "Gujarat", "Dadra And Nagar Haveli", "Daman And Diu"
        ]

        odia_states = [
            "Odisha"
        ]

        punjabi_states = [
            "Punjab"  # Punjabi script for Punjab specifically
        ]

        assamese_states = [
            "Assam"
        ]

        # Unit based on state
        if state in bengali_states:
            unit = "কুইন্টাল"
        elif state in telugu_states:
            unit = "క్వింటాల్"
        elif state in tamil_states:
            unit = "குவிண்டால்"
        elif state in kannada_states:
            unit = "ಕ್ವಿಂಟಾಲ್"
        elif state in malayalam_states:
            unit = "ക്വിന്റൽ"
        elif state in marathi_states:
            unit = "क्विंटल"
        elif state in gujarati_states:
            unit = "ક્વિન્ટલ"
        elif state in odia_states:
            unit = "କ୍ୱିଣ୍ଟାଲ"
        elif state in assamese_states:
            unit = "কুইন্টাল"
        else:
            unit = "क्विंटल"  # Hindi as default

        # No price message based on state
        if state in bengali_states or state in assamese_states:
            no_price_msg = "কোনো মান্ডি মূল্য পাওয়া যায়নি"
        elif state in telugu_states:
            no_price_msg = "మండి ధరలు అందుబాటులో లేవు"
        elif state in tamil_states:
            no_price_msg = "மண்டி விலைகள் கிடைக்கவில்லை"
        elif state in kannada_states:
            no_price_msg = "ಮಂಡಿ ಬೆಲೆಗಳು ಲಭ್ಯವಿಲ್ಲ"
        elif state in malayalam_states:
            no_price_msg = "മണ്ടി വിലകൾ ലഭ്യമല്ല"
        elif state in gujarati_states:
            no_price_msg = "મંડી ભાવ ઉપલબ્ધ નથી"
        elif state in odia_states:
            no_price_msg = "ମଣ୍ଡି ମୂଲ୍ୟ ଉପଲବ୍ଧ ନାହିଁ"
        else:
            no_price_msg = "कोई मंडी भाव उपलब्ध नहीं"

        # Header based on state
        if state in bengali_states or state in assamese_states:
            header = f"🌾 **{crop} এর মান্ডি মূল্য ({state}):**\n\n"
        elif state in telugu_states:
            header = f"🌾 **{crop} మండి ధరలు ({state}):**\n\n"
        elif state in tamil_states:
            header = f"🌾 **{crop} மண்டி விலைகள் ({state}):**\n\n"
        elif state in kannada_states:
            header = f"🌾 **{crop} ಮಂಡಿ ಬೆಲೆಗಳು ({state}):**\n\n"
        elif state in malayalam_states:
            header = f"🌾 **{crop} മണ്ടി വിലകൾ ({state}):**\n\n"
        elif state in marathi_states:
            header = f"🌾 **{crop} चे मंडी भाव ({state}):**\n\n"
        elif state in gujarati_states:
            header = f"🌾 **{crop} ના મંડી ભાવ ({state}):**\n\n"
        elif state in odia_states:
            header = f"🌾 **{crop} ର ମଣ୍ଡି ମୂଲ୍ୟ ({state}):**\n\n"
        else:
            header = f"🌾 **{crop} के मंडी भाव ({state}):**\n\n"

        # API call
        api_key = os.getenv("MANDI_API_KEY")
        url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
        params = {
            "api-key": api_key,
            "format": "json",
            "limit": 5,
            "filters[commodity]": crop,
            "filters[state]": state,
        }
        response = requests.get(url, params=params, timeout=5)
        data = response.json()
        records = data.get("records", [])

        if not records:
            return no_price_msg

        result = header
        for r in records:
            result += f"📍 **{r['market']}** ({r['district']}) → ₹{r['modal_price']}/{unit}\n\n"

        return result

    except:
        return "Mandi prices unavailable right now"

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
        weather = get_weather(city)
        st.success(weather)

    st.divider()

    # Mandi section
    st.subheader("💰 Mandi Prices")
    crop = st.text_input("Crop Name", value="Wheat")
    state = st.text_input("State", value="Uttar Pradesh")
    if st.button("Get Mandi Prices"):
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