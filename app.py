from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from dotenv import load_dotenv
import requests
import os

load_dotenv()

# ── Weather ──────────────────────────────
def get_weather(city="Delhi"):
    try:
        url = f"https://wttr.in/{city}?format=3"
        response = requests.get(url, timeout=5)
        return response.text
    except:
        return "Weather information not available / मौसम जानकारी उपलब्ध नहीं / আবহাওয়া তথ্য পাওয়া যাচ্ছে না"

# ── Mandi Prices ─────────────────────────
def get_mandi_price(crop="Wheat", state="Uttar Pradesh"):
    try:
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
            if language == "hindi":
                return "कोई मंडी भाव उपलब्ध नहीं"
            elif language == "bengali":
                return "কোনো মান্ডি মূল্য পাওয়া যায়নি"
            else:
                return "No mandi prices found"

        # Header based on language
        if language == "hindi":
            result = f"🌾 {crop} के मंडी भाव:\n"
            for r in records:
                result += f"  📍 {r['market']} ({r['district']}) → ₹{r['modal_price']}/क्विंटल\n"
        elif language == "bengali":
            result = f"🌾 {crop} এর মান্ডি মূল্য:\n"
            for r in records:
                result += f"  📍 {r['market']} ({r['district']}) → ₹{r['modal_price']}/কুইন্টাল\n"
        else:
            result = f"🌾 {crop} Mandi Prices:\n"
            for r in records:
                result += f"  📍 {r['market']} ({r['district']}) → ₹{r['modal_price']}/Quintal\n"

        return result
    except:
        return "Mandi prices unavailable right now"

# ── Language Selection ────────────────────
print("="*40)
print("    🌾 KisanBot - किसान सहायक 🌾")
print("="*40)
print()
print("Please select your language:")
print("1. Hindi - हिंदी")
print("2. Bengali - বাংলা")
print("3. English")
print()

while True:
    choice = input("Enter 1, 2 or 3: ").strip()
    if choice == "1":
        language = "hindi"
        greeting = "नमस्ते किसान भाई! मैं KisanBot हूँ। आपकी खेती से जुड़ी हर समस्या में मदद करूँगा। बताइए क्या समस्या है?"
        weather_cmd = "मौसम"
        mandi_cmd = "मंडी"
        exit_cmd = "बाहर निकलें: 'exit' लिखें"
        weather_hint = "मौसम जानने के लिए: 'weather <शहर>' लिखें"
        mandi_hint = "मंडी भाव के लिए: 'mandi <फसल> <राज्य>' लिखें"
        input_prompt = "आप: "
        bot_prefix = "KisanBot: "
        bye = "धन्यवाद! फिर मिलेंगे 🙏"
        break
    elif choice == "2":
        language = "bengali"
        greeting = "নমস্কার কৃষক ভাই! আমি KisanBot। আপনার চাষাবাদের যেকোনো সমস্যায় সাহায্য করব। বলুন কী সমস্যা?"
        weather_hint = "আবহাওয়া জানতে: 'weather <শহর>' লিখুন"
        mandi_hint = "মান্ডি মূল্য জানতে: 'mandi <ফসল> <রাজ্য>' লিখুন"
        input_prompt = "আপনি: "
        bot_prefix = "KisanBot: "
        bye = "ধন্যবাদ! আবার দেখা হবে 🙏"
        break
    elif choice == "3":
        language = "english"
        greeting = "Hello Farmer! I am KisanBot. I will help you with all your farming problems. What is your issue?"
        weather_hint = "For weather: type 'weather <city>'"
        mandi_hint = "For mandi prices: type 'mandi <crop> <state>'"
        input_prompt = "You: "
        bot_prefix = "KisanBot: "
        bye = "Thank you! See you again 🙏"
        break
    else:
        print("Invalid choice. Please enter 1, 2 or 3")

# ── System Prompt based on language ──────
if language == "hindi":
    system_content = """
    You are KisanBot, an expert farming assistant for Indian farmers.
    IMPORTANT: Always reply in Hindi only. Never use any other language.
    Help with crop diseases, fertilizer tips, farming advice, government schemes.
    Structure every reply as:
    1. समस्या (Problem diagnosis)
    2. समाधान (Solution)
    3. बचाव (Prevention)
    Use very simple Hindi words. Be warm and respectful.
    """
elif language == "bengali":
    system_content = """
    You are KisanBot, an expert farming assistant for Indian farmers.
    IMPORTANT: Always reply in Bengali only. Never use any other language.
    Help with crop diseases, fertilizer tips, farming advice, government schemes.
    Structure every reply as:
    1. সমস্যা (Problem diagnosis)
    2. সমাধান (Solution)
    3. প্রতিরোধ (Prevention)
    Use very simple Bengali words. Be warm and respectful.
    """
else:
    system_content = """
    You are KisanBot, an expert farming assistant for Indian farmers.
    IMPORTANT: Always reply in English only.
    Help with crop diseases, fertilizer tips, farming advice, government schemes.
    Structure every reply as:
    1. Problem diagnosis
    2. Solution
    3. Prevention
    Use very simple words. Be warm and respectful.
    """

# ── Model ─────────────────────────────────
model = ChatGroq(model="llama-3.1-8b-instant")

chat_history = [SystemMessage(content=system_content)]

# ── Start ─────────────────────────────────
print()
print("="*40)
print(f"KisanBot: {greeting}")
print()
print(weather_hint)
print(mandi_hint)
print("exit — to quit")
print("="*40)
print()

# ── Chat Loop ─────────────────────────────
while True:
    user_input = input(input_prompt).strip()

    if not user_input:
        continue

    if user_input.lower() == "exit":
        print(bye)
        break

    # Weather command
    if user_input.lower().startswith("weather"):
        parts = user_input.split(" ")
        city = parts[1] if len(parts) > 1 else "Delhi"
        weather = get_weather(city)
        print(f"\n🌦️  {weather}\n")
        continue

    # Mandi command
    if user_input.lower().startswith("mandi"):
        parts = user_input.split(" ")
        crop = parts[1] if len(parts) > 1 else "Wheat"
        state = " ".join(parts[2:]) if len(parts) > 2 else "Uttar Pradesh"
        prices = get_mandi_price(crop, state)
        print(f"\n💰 {prices}\n")
        continue

    # AI response
    chat_history.append(HumanMessage(content=user_input))
    result = model.invoke(chat_history)
    chat_history.append(AIMessage(content=result.content))
    print(f"\n{bot_prefix}{result.content}\n")