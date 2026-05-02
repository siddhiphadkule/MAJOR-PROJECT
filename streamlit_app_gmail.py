
import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
import json
import random
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from database import ChatbotDatabase

# ═══════════════════════════════════════════════════════════
#  NEW LINE 1 — import smtplib  (sends emails, built into Python)
#  NEW LINE 2 — import MIMEText (formats email body as text)
#  NEW LINE 3 — import MIMEMultipart (combines subject + body)
#  NO pip install needed — these come with Python already
# ═══════════════════════════════════════════════════════════
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ═══════════════════════════════════════════════════════════
#  YOUR GMAIL SETUP  ← only change these 2 lines
#
#  SENDER_EMAIL    = your Gmail address
#  SENDER_PASSWORD = the 16-char code from myaccount.google.com/apppasswords
#                    (you are generating this right now!)
#
#  Example after you paste:
#  SENDER_EMAIL    = "siddhiphadkule@gmail.com"
#  SENDER_PASSWORD = "abcd efgh ijkl mnop"
# ═══════════════════════════════════════════════════════════
SENDER_EMAIL    = "siddhiphadkule@gmail.com"  # ← your Gmail (already filled)
SENDER_PASSWORD = "bojv bdrk jyfh shiw"       # ← paste App Password here


# ─────────────────────────────────────────────
#  PAGE CONFIG  (unchanged from your file)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title=" Mental Health Assistant",
    page_icon="",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─────────────────────────────────────────────
#  GLOBAL CSS  (unchanged from your file)
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }
.stApp {
    background: linear-gradient(160deg, #e8f5e9 0%, #f1f8f4 40%, #e0f2f1 100%);
    min-height: 100vh;
}
.navbar {
    background: linear-gradient(90deg, #2e7d32 0%, #00897b 100%);
    padding: 14px 32px;
    display: flex; align-items: center; justify-content: space-between;
    box-shadow: 0 2px 12px rgba(46,125,50,0.18);
}
.navbar-brand { font-size: 1.45rem; font-weight: 700; color: white; }
.navbar-sub   { font-size: 0.8rem; color: #b9f6ca; font-weight: 400; margin-top: 1px; }
.navbar-badge {
    background: rgba(255,255,255,0.18); color: white;
    padding: 5px 14px; border-radius: 20px;
    font-size: 0.78rem; font-weight: 500;
    border: 1px solid rgba(255,255,255,0.3);
}
.welcome-banner {
    background: linear-gradient(135deg, #2e7d32 0%, #00897b 100%);
    border-radius: 16px; padding: 20px 28px; color: white;
    margin: 20px 32px 0 32px;
    display: flex; align-items: center; gap: 18px;
    box-shadow: 0 4px 20px rgba(46,125,50,0.2);
}
.welcome-icon  { font-size: 2.8rem; }
.welcome-title { font-size: 1.2rem; font-weight: 700; margin-bottom: 4px; }
.welcome-text  { font-size: 0.85rem; color: #b9f6ca; line-height: 1.5; }
.msg-card {
    background: white; border-radius: 16px;
    padding: 16px 20px; margin-bottom: 14px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.06);
    border-left: 5px solid #a5d6a7; width: 100%;
}
.user-card   { border-left-color: #00897b; background: linear-gradient(135deg,#fff,#f1f8f4); }
.bot-card    { border-left-color: #43a047; background: linear-gradient(135deg,#fff,#f9fbe7); }
.crisis-card {
    border-left-color: #e53935;
    background: linear-gradient(135deg,#fff8f8,#fff3f3);
    border: 2px solid #ef9a9a;
    animation: crisisGlow 2s ease-in-out infinite;
}
@keyframes crisisGlow {
    0%,100% { box-shadow: 0 2px 10px rgba(229,57,53,0.1); }
    50%      { box-shadow: 0 4px 20px rgba(229,57,53,0.25); }
}
.msg-header { display:flex; align-items:center; gap:8px; margin-bottom:8px; }
.msg-avatar {
    width:30px; height:30px; border-radius:50%;
    display:flex; align-items:center; justify-content:center;
    font-size:12px; font-weight:700;
}
.user-avatar   { background: linear-gradient(135deg,#00897b,#26a69a); color:white; }
.bot-avatar    { background: linear-gradient(135deg,#2e7d32,#43a047); color:white; }
.crisis-avatar { background: linear-gradient(135deg,#c62828,#e53935); color:white; }
.msg-name  { font-size:0.8rem; font-weight:600; color:#2e7d32; }
.msg-time  { font-size:0.72rem; color:#aaa; margin-left:auto; }
.msg-body  { font-size:0.92rem; color:#333; line-height:1.65; }
.crisis-body { color:#b71c1c; }
.emergency-banner {
    background: linear-gradient(135deg,#fff8e1,#fffde7);
    border: 1px solid #ffe082; border-left: 5px solid #f9a825;
    border-radius: 12px; padding: 14px 24px; text-align: center;
    font-size: 0.85rem; color: #5d4037; margin: 12px 32px 24px 32px;
}
div[data-testid="stTextInput"] input {
    border: 2px solid #a5d6a7 !important;
    border-radius: 12px !important; padding: 10px 16px !important;
    font-size: 0.92rem !important; background: #f9fbe7 !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #2e7d32 !important;
    box-shadow: 0 0 0 3px rgba(46,125,50,0.12) !important;
}
div[data-testid="stButton"] button {
    background: linear-gradient(135deg,#2e7d32,#00897b) !important;
    color: white !important; border: none !important;
    border-radius: 12px !important; font-weight: 600 !important;
    transition: all 0.2s !important;
}
div[data-testid="stButton"] button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 14px rgba(46,125,50,0.35) !important;
}
div[data-testid="stCheckbox"] label {
    color: #2e7d32 !important; font-weight:500 !important; font-size:0.88rem !important;
}
.voice-btn {
    background: linear-gradient(135deg,#2e7d32 0%,#00897b 100%);
    color:white; border:none; padding:11px 26px;
    font-size:14px; font-weight:600; border-radius:50px;
    cursor:pointer; transition:all 0.25s;
    box-shadow: 0 3px 12px rgba(46,125,50,0.3);
    font-family: Inter, sans-serif;
}
.voice-btn:hover { transform:translateY(-2px); box-shadow:0 6px 20px rgba(46,125,50,0.4); }
.voice-btn.listening {
    background: linear-gradient(135deg,#c62828,#e53935) !important;
    animation: vp 1s infinite;
}
@keyframes vp { 0%,100%{opacity:1;}50%{opacity:.8;} }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  SESSION STATE  (4 new lines added for profile)
# ─────────────────────────────────────────────
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'db' not in st.session_state:
    st.session_state.db = ChatbotDatabase()

if 'model' not in st.session_state:
    with open('intents.json', 'r') as f:
        intents = json.load(f)
    corpus, labels = [], []
    for intent in intents:
        for pattern in intent['patterns']:
            corpus.append(pattern)
            labels.append(intent['tag'])
    vectorizer = TfidfVectorizer()
    model = LogisticRegression()
    model.fit(vectorizer.fit_transform(corpus), labels)
    st.session_state.model      = model
    st.session_state.vectorizer = vectorizer
    st.session_state.intents    = intents

defaults = {
    'voice_enabled': True,
    'last_processed_input': "",
    'should_speak': False,
    'text_to_speak': "",
    'input_was_voice': False
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# 4 new session variables — store what user types in profile form
if 'profile_done'  not in st.session_state: st.session_state.profile_done  = False
if 'user_name'     not in st.session_state: st.session_state.user_name     = ""
if 'parent_name'   not in st.session_state: st.session_state.parent_name   = ""
if 'parent_email'  not in st.session_state: st.session_state.parent_email  = ""


# ─────────────────────────────────────────────
#  CRISIS DETECTION  (unchanged)
# ─────────────────────────────────────────────
CRISIS_KEYWORDS = [
    'suicide', 'kill myself', 'end my life', 'want to die',
    'harm myself', 'self harm', 'not worth living', 'better off dead',
    'no reason to live', 'end it all', 'cutting myself', 'overdose'
]

def detect_crisis(text):
    t = text.lower()
    return [kw for kw in CRISIS_KEYWORDS if kw in t]


# ═══════════════════════════════════════════════════════════
#  NEW FUNCTION — send_gmail_alert()
#
#  This is the function that sends the email to your parent.
#  It is called automatically inside get_bot_response()
#  when crisis keywords are detected in the user's message.
#
#  What it does step by step:
#  1. Writes the email subject
#  2. Writes the email body (what parent will read)
#  3. Connects to Gmail server using your credentials
#  4. Sends the email
#  5. Returns True (sent) or False (failed)
# ═══════════════════════════════════════════════════════════
def send_gmail_alert(user_name, parent_name, parent_email, crisis_message):

    subject = f"URGENT: {user_name} may need your help right now"

    body = f"""Dear {parent_name},

This is an automated alert from the Mental Health Assistant app.

WARNING: {user_name} sent a message that may indicate they are in distress.

Their message was:
"{crisis_message}"

PLEASE CHECK ON THEM IMMEDIATELY.

What you should do:
  1. Call or text {user_name} right now
  2. If no answer, go to their location
  3. If in immediate danger, call 112 or 911

Emergency helplines:
  National Suicide Prevention Lifeline: 988
  Crisis Text Line: Text HOME to 741741

Alert sent at: {datetime.now().strftime("%d %B %Y, %I:%M %p")}

You are receiving this because {user_name} listed you as their emergency contact.
"""

    try:
        msg            = MIMEMultipart()
        msg['From']    = SENDER_EMAIL
        msg['To']      = parent_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, parent_email, msg.as_string())

        return True   # email sent successfully

    except Exception as e:
        print(f"Email failed: {e}")
        return False  # email failed — app continues working normally


# ─────────────────────────────────────────────
#  BOT RESPONSE  (2 small changes inside crisis block)
# ─────────────────────────────────────────────
def get_bot_response(user_input):
    crisis = detect_crisis(user_input)
    if crisis:
        response = (
            "I'm very concerned about what you're sharing. "
            "Please call 988 — the National Suicide Prevention Lifeline — immediately. "
            "Your life matters and help is available 24/7. "
            "You can also text HOME to 741741 for the Crisis Text Line."
        )
        st.session_state.db.save_crisis(user_input, crisis, alerts_sent=0)
        st.session_state.db.save_conversation(user_input, response, is_crisis=True)

        # NEW — call send_gmail_alert when crisis is detected
        alert_sent = False
        if st.session_state.profile_done and st.session_state.parent_email:
            alert_sent = send_gmail_alert(
                user_name      = st.session_state.user_name,
                parent_name    = st.session_state.parent_name,
                parent_email   = st.session_state.parent_email,
                crisis_message = user_input
            )

        return response, True, alert_sent  # now returns 3 values

    user_vec      = st.session_state.vectorizer.transform([user_input])
    predicted_tag = st.session_state.model.predict(user_vec)[0]
    response      = "I'm here to listen. Could you tell me a little more?"
    for intent in st.session_state.intents:
        if intent['tag'] == predicted_tag:
            response = random.choice(intent['responses'])
            break
    st.session_state.db.save_conversation(user_input, response, is_crisis=False)
    return response, False, False  # now returns 3 values


# ─────────────────────────────────────────────
#  PROCESS INPUT  (1 small change — unpack 3 values)
# ─────────────────────────────────────────────
def process_user_input(user_text, from_voice=False):
    if user_text and user_text.strip() and user_text != st.session_state.last_processed_input:
        st.session_state.last_processed_input = user_text
        st.session_state.input_was_voice      = from_voice
        st.session_state.messages.append({
            'role': 'user', 'content': user_text,
            'timestamp': datetime.now().strftime("%I:%M %p"), 'is_crisis': False
        })

        # unpack 3 values now instead of 2
        response, is_crisis, alert_sent = get_bot_response(user_text)

        st.session_state.messages.append({
            'role': 'assistant', 'content': response,
            'timestamp': datetime.now().strftime("%I:%M %p"),
            'is_crisis': is_crisis,
            'alert_sent': alert_sent   # NEW — save so badge shows in chat
        })
        if from_voice or st.session_state.voice_enabled:
            st.session_state.should_speak  = True
            st.session_state.text_to_speak = response
        return True
    return False


# ═══════════════════════════════════════════════════════════
#  PROFILE FORM  (NEW — shown before chat opens)
#
#  When user opens the app they see this form first.
#  They enter:
#    - Their own name
#    - Parent / Guardian name
#    - Parent / Guardian email  ← this is where alert is sent
#
#  After clicking Save, profile_done = True
#  and the chat screen opens.
# ═══════════════════════════════════════════════════════════
if not st.session_state.profile_done:

    st.markdown("## 👋 Welcome to Mental Health Assistant")
    st.markdown("Please fill in your details before we begin.")
    st.markdown("---")

    with st.form("profile_form"):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 👤 Your Name")
            name_inp = st.text_input(
                "Your name",
                label_visibility="collapsed",
                placeholder="e.g. Siddhi Phadkule"
            )

        with col2:
            st.markdown("#### 🛡️ Parent / Guardian (Emergency Contact)")
            parent_name_inp  = st.text_input(
                "Parent name",
                label_visibility="collapsed",
                placeholder="e.g. Mom, Dad, Priya"
            )
            parent_email_inp = st.text_input(
                "Parent email",
                label_visibility="collapsed",
                placeholder="e.g. mom@gmail.com"
            )

        submitted = st.form_submit_button("✅ Save & Start Chatting", use_container_width=True)

        if submitted:
            if not name_inp.strip():
                st.error("Please enter your name.")
            elif not parent_name_inp.strip():
                st.error("Please enter your parent or guardian name.")
            elif "@" not in parent_email_inp:
                st.error("Please enter a valid email address.")
            else:
                st.session_state.user_name    = name_inp.strip()
                st.session_state.parent_name  = parent_name_inp.strip()
                st.session_state.parent_email = parent_email_inp.strip()
                st.session_state.profile_done = True
                st.rerun()

    st.stop()  # stop here — chat will not show until form is submitted


# ══════════════════════════════════════════════
#  RENDER: NAVBAR  (unchanged)
# ══════════════════════════════════════════════
stats  = st.session_state.db.get_statistics()
total  = stats['total_conversations']
crises = stats['total_crises']
rate   = f"{(stats['crisis_conversations']/total*100):.1f}%" if total > 0 else "0%"

st.markdown(f"""
<div class="navbar">
    <div>
        <div class="navbar-brand"> Mental Health Assistant</div>
        <div class="navbar-sub">Your Mental Health Companion</div>
    </div>
    <div style="display:flex;gap:10px;align-items:center;">
        <div class="navbar-badge">💬 {total} Chats</div>
        <div class="navbar-badge">🚨 {crises} Alerts</div>
        <div class="navbar-badge">📊 Crisis Rate: {rate}</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════
#  RENDER: WELCOME BANNER  (now shows user name)
# ══════════════════════════════════════════════
if not st.session_state.messages:
    st.markdown(f"""
    <div class="welcome-banner">
        <div class="welcome-icon"></div>
        <div>
            <div class="welcome-title">Hello, {st.session_state.user_name}! 👋</div>
            <div class="welcome-text">
                I am here to listen and support you through anxiety, depression, and stress.<br>
                Share how you are feeling — you are never alone. 💚<br>
                <small style="opacity:0.8;">
                    Emergency contact saved: <strong>{st.session_state.parent_name}</strong>
                </small>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════
#  RENDER: CHAT MESSAGES  (alert badge added)
# ══════════════════════════════════════════════
st.markdown('<div style="padding: 16px 32px 0 32px;">', unsafe_allow_html=True)

for message in st.session_state.messages:
    if message['role'] == 'user':
        st.markdown(f"""
        <div class="msg-card user-card">
            <div class="msg-header">
                <div class="msg-avatar user-avatar">You</div>
                <div class="msg-name">{st.session_state.user_name}</div>
                <div class="msg-time">🕐 {message['timestamp']}</div>
            </div>
            <div class="msg-body">{message['content']}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        card_cls  = "crisis-card"   if message.get('is_crisis') else "bot-card"
        av_cls    = "crisis-avatar" if message.get('is_crisis') else "bot-avatar"
        av_txt    = "🚨"            if message.get('is_crisis') else "AI"
        name_lbl  = "⚠️ Crisis Alert" if message.get('is_crisis') else "🌿 MindEase"
        body_cls  = "msg-body crisis-body" if message.get('is_crisis') else "msg-body"

        # NEW — alert badge shown below every crisis message
        # Green badge  = email reached parent successfully
        # Orange badge = email failed (SENDER_PASSWORD wrong or not set)
        alert_badge = ""
        if message.get('alert_sent'):
            alert_badge = f"""<br>
            <span style="background:#e8f5e9;color:#2e7d32;border:1px solid #a5d6a7;
            border-radius:20px;padding:3px 12px;font-size:0.75rem;font-weight:600;">
            📧 Alert sent to {st.session_state.parent_name}
            </span>"""
        elif message.get('is_crisis'):
            alert_badge = """<br>
            <span style="background:#fff3e0;color:#e65100;border:1px solid #ffcc80;
            border-radius:20px;padding:3px 12px;font-size:0.75rem;font-weight:600;">
            ⚠️ Alert failed — check SENDER_PASSWORD in the file
            </span>"""

        st.markdown(f"""
        <div class="msg-card {card_cls}">
            <div class="msg-header">
                <div class="msg-avatar {av_cls}">{av_txt}</div>
                <div class="msg-name">{name_lbl}</div>
                <div class="msg-time">🕐 {message['timestamp']}</div>
            </div>
            <div class="{body_cls}">{message['content']}</div>
            {alert_badge}
        </div>
        """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════
#  RENDER: INPUT AREA  (unchanged)
# ══════════════════════════════════════════════
st.markdown('<div style="background:white;border-top:1px solid #c8e6c9;padding:14px 32px 16px 32px;margin-top:8px;">', unsafe_allow_html=True)

r1a, r1b = st.columns([1, 5])
with r1a:
    st.session_state.voice_enabled = st.checkbox("🔊 Speak replies", value=st.session_state.voice_enabled)
with r1b:
    voice_result = components.html("""
    <div style="display:flex;align-items:center;gap:14px;padding:2px 0;">
        <button id="voiceBtn" class="voice-btn" onclick="toggleVoice()">🎤 Start Voice Input</button>
        <span id="voiceStatus" style="font-size:13px;color:#555;font-family:Inter,sans-serif;"></span>
    </div>
    <style>
    .voice-btn{background:linear-gradient(135deg,#2e7d32,#00897b);color:white;border:none;
    padding:11px 26px;font-size:14px;font-weight:600;border-radius:50px;cursor:pointer;
    transition:all .25s;box-shadow:0 3px 12px rgba(46,125,50,.3);font-family:Inter,sans-serif;}
    .voice-btn:hover{transform:translateY(-2px);box-shadow:0 6px 20px rgba(46,125,50,.4);}
    .voice-btn.listening{background:linear-gradient(135deg,#c62828,#e53935)!important;animation:vp 1s infinite;}
    @keyframes vp{0%,100%{opacity:1;}50%{opacity:.8;}}
    </style>
    <script>
    let recognition,isListening=false;
    const sd=window.parent.document;
    if('webkitSpeechRecognition' in window||'SpeechRecognition' in window){
        recognition=new(window.SpeechRecognition||window.webkitSpeechRecognition)();
        recognition.continuous=false;recognition.interimResults=false;recognition.lang='en-US';
        recognition.onstart=()=>{
            isListening=true;
            document.getElementById('voiceBtn').classList.add('listening');
            document.getElementById('voiceBtn').innerHTML='🔴 Listening...';
            document.getElementById('voiceStatus').innerHTML='🎙️ Speak now...';
        };
        recognition.onresult=(e)=>{
            const t=e.results[0][0].transcript;
            document.getElementById('voiceStatus').innerHTML='✅ Heard: <i>'+t+'</i>';
            window.parent.postMessage({type:'streamlit:setComponentValue',value:t},'*');
            setTimeout(()=>{
                const inp=sd.querySelector('input[placeholder="Type your message here..."]');
                if(inp){
                    inp.value=t;
                    inp.dispatchEvent(new Event('input',{bubbles:true}));
                    inp.dispatchEvent(new Event('change',{bubbles:true}));
                    setTimeout(()=>{const b=sd.querySelector('button[kind="primary"]');if(b)b.click();},300);
                }
            },400);
            setTimeout(()=>{
                document.getElementById('voiceBtn').classList.remove('listening');
                document.getElementById('voiceBtn').innerHTML='🎤 Start Voice Input';
                isListening=false;
            },1200);
        };
        recognition.onerror=(e)=>{
            document.getElementById('voiceStatus').innerHTML='❌ Error: '+e.error;
            document.getElementById('voiceBtn').classList.remove('listening');
            document.getElementById('voiceBtn').innerHTML='🎤 Start Voice Input';
            isListening=false;
        };
        recognition.onend=()=>{
            isListening=false;
            document.getElementById('voiceBtn').classList.remove('listening');
            document.getElementById('voiceBtn').innerHTML='🎤 Start Voice Input';
        };
    } else {
        document.getElementById('voiceStatus').innerHTML='❌ Use Chrome/Edge for voice.';
        document.getElementById('voiceBtn').disabled=true;
    }
    function toggleVoice(){if(!isListening)recognition.start();else recognition.stop();}
    </script>
    """, height=65)

r2a, r2b, r2c = st.columns([6, 1, 1])
with r2a:
    text_input = st.text_input(
        "msg", key="text_input_field",
        label_visibility="collapsed",
        placeholder="Type your message here..."
    )
with r2b:
    send_button = st.button("Send ➤", use_container_width=True)
with r2c:
    if st.button("🗑️ Clear", use_container_width=True):
        st.session_state.messages = []
        st.session_state.last_processed_input = ""
        st.rerun()

st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════
#  HANDLE EVENTS  (unchanged)
# ══════════════════════════════════════════════
if voice_result and isinstance(voice_result, str) and voice_result.strip():
    if process_user_input(voice_result, from_voice=True):
        st.rerun()

if send_button and text_input:
    if process_user_input(text_input, from_voice=False):
        st.rerun()


# ══════════════════════════════════════════════
#  VOICE OUTPUT  (unchanged)
# ══════════════════════════════════════════════
if st.session_state.should_speak and st.session_state.text_to_speak:
    speak_text = ' '.join(
        st.session_state.text_to_speak
        .replace('"','').replace("'",'')
        .replace('\n',' ').replace('\r',' ')
        .split()
    )
    components.html(f"""
    <div id="spk" style="background:linear-gradient(135deg,#2e7d32,#00897b);color:white;
    padding:6px 16px;border-radius:20px;font-size:13px;font-weight:600;
    font-family:Inter,sans-serif;display:inline-flex;align-items:center;gap:6px;
    animation:pp 1s infinite;">🔊 Speaking...</div>
    <style>@keyframes pp{{0%,100%{{opacity:1;}}50%{{opacity:.6;}}}}</style>
    <script>
    (function(){{
        const txt=`{speak_text}`;
        function go(){{
            if(!('speechSynthesis' in window))return;
            window.speechSynthesis.cancel();
            const u=new SpeechSynthesisUtterance(txt);
            u.rate=0.88;u.pitch=1.0;u.volume=1.0;u.lang='en-US';
            const vs=window.speechSynthesis.getVoices();
            const pv=vs.find(v=>v.lang==='en-US'&&v.name.includes('Google'))||vs[0];
            if(pv)u.voice=pv;
            u.onend=()=>{{const e=document.getElementById('spk');if(e)e.style.display='none';}};
            window.speechSynthesis.speak(u);
        }}
        const v=window.speechSynthesis.getVoices();
        if(v.length>0)setTimeout(go,350);
        else window.speechSynthesis.onvoiceschanged=()=>setTimeout(go,350);
    }})();
    </script>
    """, height=50)
    st.session_state.should_speak  = False
    st.session_state.text_to_speak = ""


# ══════════════════════════════════════════════
#  EMERGENCY BANNER  (unchanged)
# ══════════════════════════════════════════════
st.markdown("""
<div class="emergency-banner">
    <strong>⚠️ Emergency Resources — Available 24/7</strong><br>
    📞 Call <strong>988</strong> — National Suicide Prevention Lifeline &nbsp;|&nbsp;
    💬 Text <strong>HOME</strong> to <strong>741741</strong> — Crisis Text Line &nbsp;|&nbsp;
    🚨 <strong>911</strong> — Immediate Emergency
</div>
""", unsafe_allow_html=True)
