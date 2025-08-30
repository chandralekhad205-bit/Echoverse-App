# app.py (Offline Only with Real TTS)
# Run: streamlit run app.py
# Requirements: pip install streamlit pyttsx3

import os
import json
import time
import tempfile
import streamlit as st
import pyttsx3

# ---------------- QUOTA SETTINGS ----------------
DAILY_LIMIT = 20
MIN_DELAY = 5
MAX_INPUT_CHARS = 800
USAGE_FILE = "usage.json"

def load_usage():
    if os.path.exists(USAGE_FILE):
        with open(USAGE_FILE, "r") as f:
            data = json.load(f)
    else:
        data = {"date": time.strftime("%Y-%m-%d"), "requests": 0}
    if data["date"] != time.strftime("%Y-%m-%d"):
        data = {"date": time.strftime("%Y-%m-%d"), "requests": 0}
    return data

def save_usage(data):
    with open(USAGE_FILE, "w") as f:
        json.dump(data, f)

usage = load_usage()

# ---------------- OFFLINE AI FUNCTIONS ----------------
def fake_rewrite(text, tone):
    return f"[{tone} narration style]\n\n{text}"

def fake_tts(text, output_file):
    engine = pyttsx3.init()
    # Optional: adjust voice & rate
    engine.setProperty("rate", 160)   # speaking speed
    voices = engine.getProperty("voices")
    if voices:
        engine.setProperty("voice", voices[0].id)  # choose first available voice
    # Save to WAV
    output_wav = output_file.replace(".mp3", ".wav")
    engine.save_to_file(text, output_wav)
    engine.runAndWait()
    return output_wav

# ---------------- STREAMLIT SETTINGS ----------------
st.set_page_config(
    page_title="EchoVerse – Offline Demo (with TTS)",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.sidebar.image("https://i.ibb.co/NWc0Kjd/echoverse-logo.png", width=200)
st.sidebar.title("📌 Navigation")
page = st.sidebar.radio("Go to:", ["🏠 Home", "🎶 Demo", "ℹ About", "📬 Contact"])

# Quota Sidebar
used = usage["requests"]
remaining = max(0, DAILY_LIMIT - used)
st.sidebar.markdown(
    f"""
    ### 🔒 Quota (Shared)
    - Used: *{used} / {DAILY_LIMIT}*
    - Remaining: *{remaining}*
    - Cooldown: *{MIN_DELAY}s*
    - Max input: *{MAX_INPUT_CHARS} chars*
    """
)

if "last_request" not in st.session_state:
    st.session_state.last_request = 0

# ---------------- HOME ----------------
if page == "🏠 Home":
    st.markdown(
        """
        # 🎧 EchoVerse – Offline TTS Demo

        Welcome to EchoVerse (Offline Edition).  
        This version works 100% *offline* – no API keys, no internet needed.  

        ### Features
        - Text rewrite (simulated locally)  
        - Real voice narration via pyttsx3  
        - Downloadable audio files  
        - Hackathon-ready Streamlit UI  

        ---
        👉 Try the Demo in the sidebar!
        """
    )

# ---------------- DEMO ----------------
elif page == "🎶 Demo":
    st.title("🎶 EchoVerse Demo – Try it Yourself!")

    if used >= DAILY_LIMIT:
        st.error("⚠ Daily quota reached. Try again tomorrow.")
        st.stop()

    now = time.time()
    if now - st.session_state.last_request < MIN_DELAY:
        st.warning("⏳ Please wait a few seconds before another request.")
        st.stop()

    st.subheader("📥 Input Text or Upload File")
    text_input = st.text_area("Paste text here", height=150, max_chars=MAX_INPUT_CHARS)
    uploaded_file = st.file_uploader("...or upload a .txt file", type=["txt"])

    original_text = text_input
    if uploaded_file is not None:
        file_content = uploaded_file.read().decode("utf-8")
        if len(file_content) > MAX_INPUT_CHARS:
            st.error(f"⚠ Uploaded file too long (max {MAX_INPUT_CHARS} chars).")
            st.stop()
        original_text = file_content

    if not original_text:
        st.info("ℹ Paste text or upload a file to continue.")
        st.stop()

    if len(original_text) > MAX_INPUT_CHARS:
        st.error(f"⚠ Input too long! Limit is {MAX_INPUT_CHARS} characters.")
        st.stop()

    st.subheader("🎭 Tone & Voice Customization")
    tone = st.radio("Select narration tone:", ["Neutral", "Suspenseful", "Inspiring"], index=0, horizontal=True)

    if st.button("🎶 Generate Narration"):
        with st.spinner("🔄 Rewriting text (simulated)..."):
            rewritten_text = fake_rewrite(original_text, tone)

        st.subheader("📝 Original vs Rewritten Text")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### Original Text")
            st.write(original_text)
        with col2:
            st.markdown(f"### {tone} Tone")
            st.write(rewritten_text)

        with st.spinner("🔊 Generating narration (offline TTS)..."):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
                audio_file = fake_tts(rewritten_text, tmp.name)
                tmp_path = audio_file

            st.success("✅ Narration generated (offline TTS)!")
            st.audio(tmp_path, format="audio/wav")
            with open(tmp_path, "rb") as f:
                st.download_button("⬇ Download Audio", data=f, file_name="echoverse_output.wav", mime="audio/wav")

        # Update usage
        usage["requests"] += 1
        save_usage(usage)
        st.session_state.last_request = time.time()

# ---------------- ABOUT ----------------
elif page == "ℹ About":
    st.title("ℹ About EchoVerse (Offline)")
    st.markdown(
        """
        EchoVerse (Offline Edition) demonstrates how text can be turned into *spoken audio*  
        without any API calls or internet connection.  

        ### Features
        - ✅ Tone-Aware Rewriting (simulated locally)  
        - ✅ Real Voice Narration (offline TTS via pyttsx3)  
        - ✅ Downloadable Audiobooks  
        - ✅ Sleek Streamlit UI  

        ⚡ 100% Offline – No API keys required.
        """
    )

# ---------------- CONTACT ----------------
elif page == "📬 Contact":
    st.title("📬 Contact Us")
    st.markdown(
        """
        For questions, collaborations, or feedback, reach out to the EchoVerse team.  

        ---
        Made with ❤ for Hackathons.
        """
    )
