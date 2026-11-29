
import streamlit as st
from sarvamai import SarvamAI

st.set_page_config(
    page_title="VoiceBridge AI",
    page_icon="🎙️",
    layout="wide"
)

languages = {
    "Tamil": "ta-IN",
    "English": "en-IN",
    "Hindi": "hi-IN",
    "Telugu": "te-IN",
    "Malayalam": "ml-IN",
    "Kannada": "kn-IN",
    "Bengali": "bn-IN",
    "Marathi": "mr-IN",
    "Gujarati": "gu-IN",
    "Punjabi": "pa-IN"
}

tasks = {
    "Everyday communication": "Speak naturally to communicate everyday needs.",
    "Leave request": "Speak your leave request.",
    "Travel & directions": "Ask for travel help or directions.",
    "Shopping & services": "Communicate shopping or service requirements.",
    "Appointment request": "Request or discuss an appointment.",
    "General request": "Speak any general request."
}

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #081225, #101D3A, #182650);
    color: #F8FAFC;
}

.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}

h1, h2, h3, p, label {
    color: #F8FAFC !important;
}

.hero {
    background: linear-gradient(120deg, #14264B, #3730A3);
    border: 1px solid #5369A6;
    border-radius: 22px;
    padding: 30px;
    text-align: center;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 42px;
    font-weight: 800;
}

.hero p {
    color: #C7D2FE !important;
    font-size: 17px;
}

.panel {
    background: #14213D;
    border: 1px solid #31466F;
    border-radius: 18px;
    padding: 22px;
}

.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #06B6D4, #6366F1);
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: 700;
    min-height: 48px;
}

.stDownloadButton > button {
    width: 100%;
    border-radius: 12px;
    color: #111827 !important;
    -webkit-text-fill-color: #111827 !important;
    background-color: #FFFFFF !important;
}

.stDownloadButton > button p {
    color: #111827 !important;
}

/* Text area styling */
.stTextArea textarea {
    color: #111827 !important;
    -webkit-text-fill-color: #111827 !important;
    background-color: #F1F5F9 !important;
}

/* Info box styling */
[data-testid="stAlert"] {
    background-color: #FFFFFF !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
}

/* Footer */
.footer {
    text-align: center;
    color: #94A3B8;
    padding: 25px;
}
</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown("""
<div class="hero">
    <h1>🎙️ VoiceBridge AI</h1>
    <p>Voice-first Everyday Communication Assistant</p>
    <p>Speak naturally. Complete everyday communication across languages.</p>
</div>
""", unsafe_allow_html=True)

# ---------- TASK SELECTION ----------
st.markdown("### 🧭 Choose your communication task")

task = st.selectbox(
    "What do you want to do?",
    list(tasks.keys())
)

st.caption(tasks[task])

task_examples = {
    "Everyday communication": "Example: I need help with something.",
    "Leave request": "Example: I need leave for one day.",
    "Travel & directions": "Example: How can I reach the railway station?",
    "Shopping & services": "Example: I would like to buy this item.",
    "Appointment request": "Example: I need an appointment tomorrow.",
    "General request": "Example: Could you please help me?"
}

st.info(task_examples[task])

# ---------- LANGUAGE SETTINGS ----------
st.markdown("### 🌐 Language settings")

col1, col2 = st.columns(2)

with col1:
    source = st.selectbox(
        "Speak in",
        list(languages.keys()),
        index=0
    )

with col2:
    target_options = [
        language for language in languages
        if language != source
    ]

    target = st.selectbox(
        "Translate into",
        target_options,
        index=0
    )

# ---------- VOICE INPUT ----------
st.markdown("### 🎤 Voice input")

st.info("Select your task and languages, then record your message.")

audio = st.audio_input("Record your voice")

if st.button("✨ Process my voice", use_container_width=True):

    if audio is None:
        st.warning("Please record your voice first.")

    else:
        try:
            client = SarvamAI(
                api_subscription_key=st.secrets["SARVAM_API_KEY"]
            )

            with st.spinner("Recognizing your speech..."):

                result = client.speech_to_text.transcribe(
                    file=("recording.wav", audio.getvalue(), "audio/wav"),
                    model="saaras:v4",
                    language_code=languages[source],
                    mode="transcribe"
                )

                st.session_state["spoken_text"] = result.transcript
                st.session_state["spoken_language"] = source
                st.session_state["task"] = task
                st.session_state.pop("translated_text", None)

            st.success("Speech recognized successfully!")

        except Exception as e:
            st.error(f"Speech recognition failed: {e}")

# ---------- RECOGNIZED MESSAGE ----------
if st.session_state.get("spoken_text"):

    st.markdown("### 📝 Recognized message")

    st.text_area(
        "Your speech",
        value=st.session_state["spoken_text"],
        height=130,
        disabled=True
    )

    st.markdown("### 🌍 Translation")

    if st.button("Translate my message"):

        try:
            client = SarvamAI(
                api_subscription_key=st.secrets["SARVAM_API_KEY"]
            )

            with st.spinner("Translating your message..."):

                translation = client.text.translate(
                    input=st.session_state["spoken_text"],
                    source_language_code=languages[
                        st.session_state["spoken_language"]
                    ],
                    target_language_code=languages[target],
                    model="mayura:v1"
                )

                st.session_state["translated_text"] = (
                    translation.translated_text
                )

                st.session_state["target_language"] = target

            st.success("Translation completed!")

        except Exception as e:
            st.error(f"Translation failed: {e}")

# ---------- TRANSLATION RESULT ----------
if st.session_state.get("translated_text"):

    st.markdown("### ✨ Ready-to-use message")

    st.markdown(
        f"**Task:** {st.session_state.get('task', task)}"
    )

    st.code(
        st.session_state["translated_text"],
        language=None
    )

    st.download_button(
        "⬇️ Download message",
        data=st.session_state["translated_text"],
        file_name="VoiceBridge_Message.txt",
        mime="text/plain"
    )

# ---------- FOOTER ----------
st.markdown("""
<div class="footer">
    VOICEBRIDGE AI · Powered by Sarvam AI<br>
    Everyday communication made accessible through voice.
</div>
""", unsafe_allow_html=True)
