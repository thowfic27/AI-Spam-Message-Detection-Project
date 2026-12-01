import streamlit as st
import joblib
from pathlib import Path
import warnings

# Suppress scikit-learn unpickling warnings
warnings.filterwarnings("ignore")

# -----------------------------
# Page configuration
# -----------------------------
st.set_page_config(
    page_title="AI Powered Spam Message Detector",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# -----------------------------
# Session State Management
# -----------------------------
# Default theme is light mode as requested
if "theme" not in st.session_state:
    st.session_state.theme = "light"

if "page" not in st.session_state:
    st.session_state.page = "home"

if "message_input" not in st.session_state:
    st.session_state.message_input = ""

if "prediction_result" not in st.session_state:
    st.session_state.prediction_result = None

# Navigation helper
def go_to_page(page_name):
    st.session_state.page = page_name
    st.rerun()

# -----------------------------
# Dynamic Theme Design Tokens
# -----------------------------
is_light = (st.session_state.theme == "light")

if is_light:
    bg_style = "linear-gradient(180deg, #F8FAFC 0%, #EEF2F6 100%)"
    body_color = "#0F172A"
    sub_color = "#475569"
    card_bg = "rgba(255, 255, 255, 0.95)"
    card_border = "#E2E8F0"
    card_shadow = "0 18px 36px rgba(15, 23, 42, 0.07)"
    badge_bg = "rgba(99, 102, 241, 0.08)"
    badge_border = "rgba(99, 102, 241, 0.25)"
    badge_text = "#4F46E5"
    feature_bg = "#FFFFFF"
    feature_border = "#E2E8F0"
    feature_title_color = "#1E293B"
    feature_shadow = "0 4px 12px rgba(15, 23, 42, 0.04)"
    input_bg = "#FFFFFF"
    input_border = "#CBD5E1"
    input_color = "#0F172A"
    message_bg = "#F1F5F9"
    message_border = "#CBD5E1"
    message_color = "#1E293B"
    stat_bg = "#FFFFFF"
    stat_border = "#E2E8F0"
    stat_val_color = "#0F172A"
    step_inactive_bg = "#E2E8F0"
    step_inactive_color = "#64748B"
    toggle_btn_label = "🌙 Dark Mode"
    
    # Verdict styles
    verdict_spam_bg = "linear-gradient(135deg, #FEF2F2 0%, #FEE2E2 100%)"
    verdict_spam_border = "#FCA5A5"
    verdict_spam_title = "#DC2626"
    verdict_spam_sub = "#7F1D1D"
    
    verdict_ham_bg = "linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%)"
    verdict_ham_border = "#6EE7B7"
    verdict_ham_title = "#059669"
    verdict_ham_sub = "#064E3B"
else:
    bg_style = "linear-gradient(180deg, #0B0F19 0%, #111827 100%)"
    body_color = "#F8FAFC"
    sub_color = "#94A3B8"
    card_bg = "linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(255, 255, 255, 0.02) 100%)"
    card_border = "rgba(255, 255, 255, 0.12)"
    card_shadow = "0 20px 40px rgba(0, 0, 0, 0.35)"
    badge_bg = "rgba(99, 102, 241, 0.15)"
    badge_border = "rgba(99, 102, 241, 0.35)"
    badge_text = "#A5B4FC"
    feature_bg = "rgba(255, 255, 255, 0.03)"
    feature_border = "rgba(255, 255, 255, 0.08)"
    feature_title_color = "#F8FAFC"
    feature_shadow = "none"
    input_bg = "rgba(15, 23, 42, 0.55)"
    input_border = "rgba(255, 255, 255, 0.15)"
    input_color = "#F8FAFC"
    message_bg = "rgba(15, 23, 42, 0.6)"
    message_border = "rgba(255, 255, 255, 0.18)"
    message_color = "#E2E8F0"
    stat_bg = "rgba(255, 255, 255, 0.05)"
    stat_border = "rgba(255, 255, 255, 0.1)"
    stat_val_color = "#F8FAFC"
    step_inactive_bg = "rgba(255, 255, 255, 0.06)"
    step_inactive_color = "#64748B"
    toggle_btn_label = "☀️ Light Mode"
    
    # Verdict styles
    verdict_spam_bg = "radial-gradient(circle at top right, rgba(239, 68, 68, 0.18), rgba(220, 38, 38, 0.06))"
    verdict_spam_border = "rgba(239, 68, 68, 0.45)"
    verdict_spam_title = "#F87171"
    verdict_spam_sub = "#CBD5E1"
    
    verdict_ham_bg = "radial-gradient(circle at top right, rgba(16, 185, 129, 0.18), rgba(5, 150, 105, 0.06))"
    verdict_ham_border = "rgba(16, 185, 129, 0.45)"
    verdict_ham_title = "#34D399"
    verdict_ham_sub = "#CBD5E1"

# -----------------------------
# Global Styling & Modern CSS System
# -----------------------------
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}}

.stApp {{
    background: {bg_style} !important;
    color: {body_color} !important;
    transition: background 0.3s ease, color 0.3s ease;
}}

/* Top header cleanup */
#MainMenu {{visibility: hidden;}}
footer {{visibility: hidden;}}
header {{visibility: hidden;}}

/* Glass container card */
.glass-card {{
    background: {card_bg};
    border: 1px solid {card_border};
    border-radius: 20px;
    padding: 2.2rem;
    box-shadow: {card_shadow};
    margin-bottom: 1.5rem;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    transition: all 0.3s ease;
}}

/* Gradient Hero Typography */
.hero-title {{
    font-size: 2.75rem;  
    font-weight: 800;
    line-height: 1.2;
    text-align: center;
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 50%, #DB2777 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.8rem;
    letter-spacing: -0.02em;
}}

.hero-subtitle {{
    font-size: 1.12rem;
    text-align: center;
    color: {sub_color};
    max-width: 600px;
    margin: 0 auto 1.8rem auto;
    line-height: 1.6;
}}

/* Step Breadcrumb Indicator */
.step-tracker {{
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 0.8rem;
    margin: 1rem 0 2rem 0;
}}

.step-pill {{
    padding: 0.35rem 1rem;
    border-radius: 9999px;
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.02em;
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    transition: all 0.2s ease;
}}

.step-active {{
    background: linear-gradient(135deg, #6366F1, #8B5CF6);
    color: #FFFFFF !important;
    box-shadow: 0 4px 14px rgba(99, 102, 241, 0.4);
}}

.step-inactive {{
    background: {step_inactive_bg};
    color: {step_inactive_color} !important;
}}

/* Feature grid */
.feature-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1rem;
    margin: 2rem 0 1.5rem 0;
}}

.feature-box {{
    background: {feature_bg};
    border: 1px solid {feature_border};
    border-radius: 16px;
    padding: 1.25rem 1rem;
    text-align: center;
    box-shadow: {feature_shadow};
    transition: transform 0.2s ease, border-color 0.2s ease;
}}

.feature-box:hover {{
    transform: translateY(-3px);
    border-color: rgba(99, 102, 241, 0.5);
}}

.feature-icon {{
    font-size: 1.8rem;
    margin-bottom: 0.5rem;
}}

.feature-title {{
    font-weight: 700;
    font-size: 0.95rem;
    color: {feature_title_color};
    margin-bottom: 0.25rem;
}}

.feature-desc {{
    font-size: 0.8rem;
    color: {sub_color};
    line-height: 1.4;
}}

/* Textarea input customization */
.stTextArea textarea {{
    background-color: {input_bg} !important;
    border: 1px solid {input_border} !important;
    color: {input_color} !important;
    border-radius: 14px !important;
    font-size: 0.98rem !important;
    line-height: 1.5 !important;
    padding: 0.85rem 1rem !important;
}}

.stTextArea textarea:focus {{
    border-color: #6366F1 !important;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.2) !important;
}}

/* Message Quote Block */
.message-preview {{
    background: {message_bg};
    border: 1px dashed {message_border};
    border-left: 4px solid #6366F1;
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    color: {message_color};
    font-size: 0.95rem;
    line-height: 1.6;
    margin: 1.5rem 0;
    font-style: italic;
    word-break: break-word;
}}

/* Custom stats pill */
.stats-container {{
    display: flex;
    justify-content: center;
    gap: 1rem;
    margin: 1.5rem 0;
}}

.stat-pill {{
    background: {stat_bg};
    border: 1px solid {stat_border};
    border-radius: 14px;
    padding: 0.75rem 1.25rem;
    text-align: center;
    min-width: 130px;
    box-shadow: {feature_shadow};
}}

.stat-value {{
    font-size: 1.4rem;
    font-weight: 700;
    color: {stat_val_color};
}}

.stat-label {{
    font-size: 0.75rem;
    color: {sub_color};
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-top: 0.2rem;
}}

/* Streamlit button enhancement */
div.stButton > button {{
    border-radius: 12px !important;
    font-weight: 600 !important;
    letter-spacing: 0.01em !important;
    padding: 0.6rem 1.3rem !important;
    transition: all 0.2s ease-in-out !important;
}}

div.stButton > button:hover {{
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 18px rgba(99, 102, 241, 0.22) !important;
}}

/* Primary Hero Button */
.hero-cta div.stButton > button {{
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 50%, #DB2777 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    font-size: 1.12rem !important;
    padding: 0.85rem 2rem !important;
    box-shadow: 0 10px 25px rgba(79, 70, 229, 0.35) !important;
}}

/* Theme Toggle Button in top bar */
.theme-toggle-wrap div.stButton > button {{
    font-size: 0.85rem !important;
    padding: 0.4rem 0.9rem !important;
    border-radius: 9999px !important;
    background: {'#FFFFFF' if is_light else 'rgba(255, 255, 255, 0.08)'} !important;
    border: 1px solid {'#CBD5E1' if is_light else 'rgba(255, 255, 255, 0.15)'} !important;
    color: {body_color} !important;
}}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Top Navigation & Theme Toggle Bar
# -----------------------------
top_col_brand, top_col_theme = st.columns([4, 1.8])

with top_col_brand:
    st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 0.5rem; padding: 0.25rem 0;">
            <span style="font-size: 1.3rem;">🛡️</span>
            <span style="font-weight: 800; font-size: 1.05rem; letter-spacing: -0.01em; color: {body_color};">
                AntiSpam AI
            </span>
        </div>
    """, unsafe_allow_html=True)

with top_col_theme:
    st.markdown('<div class="theme-toggle-wrap">', unsafe_allow_html=True)
    if st.button(toggle_btn_label, key="toggle_theme_btn", use_container_width=True):
        st.session_state.theme = "dark" if is_light else "light"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------
# Load Model & Vectorizer
# -----------------------------
MODEL_PATH = Path(__file__).parent / "spam_model.joblib"

@st.cache_resource
def load_model():
    artifact = joblib.load(MODEL_PATH)
    return artifact["model"], artifact["vectorizer"]

try:
    model, vectorizer = load_model()
except FileNotFoundError:
    st.error("⚠️ Model file not found. Place `spam_model.joblib` in the project folder.")
    st.stop()

# -----------------------------
# Breadcrumb Navigation Header
# -----------------------------
def render_step_tracker(current_step):
    steps = [
        ("home", "1", "Welcome"),
        ("check", "2", "Message Check"),
        ("result", "3", "Verdict")
    ]
    html = '<div class="step-tracker">'
    for page_key, num, label in steps:
        active_class = "step-active" if current_step == page_key else "step-inactive"
        html += f'<div class="step-pill {active_class}"><span>{num}.</span> {label}</div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


# ==============================================================================
# PAGE 1: FRONT / LANDING PAGE
# ==============================================================================
if st.session_state.page == "home":
    render_step_tracker("home")

    st.markdown(f"""
        <div class="glass-card" style="text-align: center; padding-top: 2.8rem; padding-bottom: 2.8rem;">
            <div style="font-size: 3.5rem; margin-bottom: 0.6rem;">🛡️</div>
            <h1 class="hero-title">AI Powered Spam Message Detector</h1>
            <p class="hero-subtitle">
                Harness state-of-the-art Natural Language Processing and Machine Learning 
                to instantly safeguard your communications against phishing, scams, and deceptive text.
            </p>
            <div style="display: inline-block; padding: 0.4rem 1.1rem; background: {badge_bg}; border: 1px solid {badge_border}; border-radius: 9999px; font-size: 0.85rem; font-weight: 600; color: {badge_text}; margin-bottom: 1.8rem;">
                ✨ Trained on real-world SMS & messaging datasets
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Prominent Call To Action button under the project name
    col_l, col_btn, col_r = st.columns([1, 2, 1])
    with col_btn:
        st.markdown('<div class="hero-cta">', unsafe_allow_html=True)
        if st.button("🚀 Try your own message", use_container_width=True, type="primary"):
            go_to_page("check")
        st.markdown('</div>', unsafe_allow_html=True)

    # Feature highlights grid
    st.markdown(f"""
        <div class="feature-grid">
            <div class="feature-box">
                <div class="feature-icon">⚡</div>
                <div class="feature-title">Instant Inference</div>
                <div class="feature-desc">Sub-second classification with TF-IDF and Naive Bayes NLP architecture.</div>
            </div>
            <div class="feature-box">
                <div class="feature-icon">🔍</div>
                <div class="feature-title">Scam & Phishing Defense</div>
                <div class="feature-desc">Detects deceptive lottery offers, fake links, urgent requests, and spam patterns.</div>
            </div>
            <div class="feature-box">
                <div class="feature-icon">🔒</div>
                <div class="feature-title">Privacy Preserving</div>
                <div class="feature-desc">Your messages are evaluated locally in-memory without persistent storage.</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.caption(
        f"<div style='text-align: center; color: {sub_color}; margin-top: 1.5rem; font-size: 0.8rem;'>"
        "Designed for educational & demonstration purposes • Antigravity AI</div>",
        unsafe_allow_html=True
    )


# ==============================================================================
# PAGE 2: MESSAGE CHECKING PAGE
# ==============================================================================
elif st.session_state.page == "check":
    render_step_tracker("check")

    st.markdown(f"""
        <div style="text-align: center; margin-bottom: 1.5rem;">
            <h2 style="font-size: 2rem; font-weight: 700; color: {body_color}; margin-bottom: 0.3rem;">
                📥 Inspect Your Message
            </h2>
            <p style="color: {sub_color}; font-size: 0.95rem;">
                Paste or type any SMS, email subject, or chat message to analyze its authenticity.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Quick preset sample buttons
    st.markdown(f"<p style='font-size: 0.85rem; font-weight: 600; color: {sub_color}; margin-bottom: 0.4rem;'>⚡ Quick sample presets:</p>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    
    with c1:
        if st.button("🎁 Prize Scam", use_container_width=True):
            st.session_state.message_input = "Congratulations! You have won a $1,000 gift card. Click http://bit.ly/claim-prize now to claim your cash before it expires!"
            st.rerun()
    with c2:
        if st.button("💬 Normal Chat", use_container_width=True):
            st.session_state.message_input = "Hey, are you free for lunch today around 1 PM? Let me know so we can grab a table."
            st.rerun()
    with c3:
        if st.button("💳 Bank Alert", use_container_width=True):
            st.session_state.message_input = "URGENT: Your bank account has been suspended due to suspicious activity. Verify your identity immediately at http://secure-bank-login.com"
            st.rerun()

    # Message text input area
    user_text = st.text_area(
        "Message Content",
        value=st.session_state.message_input,
        placeholder="Type or paste a message here (e.g., 'Congratulations! You won free tickets...')...",
        height=160,
        help="Paste any suspicious or regular message to classify."
    )
    # Sync state with textarea
    st.session_state.message_input = user_text

    # Action buttons
    col_back, col_submit = st.columns([1, 2])

    with col_back:
        if st.button("⬅️ Back to Home", use_container_width=True):
            go_to_page("home")

    with col_submit:
        if st.button("🔍 Detect Spam", use_container_width=True, type="primary"):
            cleaned_text = user_text.strip()
            if not cleaned_text:
                st.warning("⚠️ Please enter a message to analyze before submitting.")
            else:
                # Run classification & probability extraction
                transformed_input = vectorizer.transform([cleaned_text])
                prediction_label = model.predict(transformed_input)[0]

                # Check if model supports predict_proba
                spam_prob = None
                ham_prob = None
                if hasattr(model, "predict_proba"):
                    classes = list(model.classes_)
                    probas = model.predict_proba(transformed_input)[0]
                    spam_idx = classes.index("spam") if "spam" in classes else 1
                    ham_idx = classes.index("ham") if "ham" in classes else 0
                    spam_prob = round(float(probas[spam_idx]) * 100, 1)
                    ham_prob = round(float(probas[ham_idx]) * 100, 1)

                is_spam = (prediction_label.lower() == "spam")

                # Store analysis result
                st.session_state.prediction_result = {
                    "is_spam": is_spam,
                    "label": prediction_label,
                    "message": cleaned_text,
                    "spam_prob": spam_prob,
                    "ham_prob": ham_prob,
                    "char_count": len(cleaned_text),
                    "word_count": len(cleaned_text.split())
                }

                # Direct to the result page!
                go_to_page("result")


# ==============================================================================
# PAGE 3: RESULT PAGE
# ==============================================================================
elif st.session_state.page == "result":
    render_step_tracker("result")

    result = st.session_state.prediction_result

    # Fallback if accessed without a prediction
    if not result:
        st.info("No message evaluated yet. Please submit a message first.")
        if st.button("Go to Message Checker", type="primary"):
            go_to_page("check")
        st.stop()

    is_spam = result["is_spam"]

    # Dynamic verdict card based on classification and active theme
    if is_spam:
        st.markdown(f"""
            <div style="background: {verdict_spam_bg}; border: 1.5px solid {verdict_spam_border}; border-radius: 20px; padding: 2.2rem; text-align: center; margin-bottom: 1.5rem; box-shadow: 0 10px 25px rgba(239, 68, 68, 0.12);">
                <div style="font-size: 3.5rem; margin-bottom: 0.5rem;">🚨</div>
                <div style="color: {verdict_spam_title}; font-size: 2rem; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 0.5rem;">SPAM DETECTED</div>
                <p style="color: {verdict_spam_sub}; font-size: 1.02rem; max-width: 520px; margin: 0 auto; line-height: 1.5;">
                    The machine learning model determined this message contains patterns, 
                    phrasing, or triggers typical of <strong>unsolicited spam, phishing, or scam attempts</strong>.
                </p>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div style="background: {verdict_ham_bg}; border: 1.5px solid {verdict_ham_border}; border-radius: 20px; padding: 2.2rem; text-align: center; margin-bottom: 1.5rem; box-shadow: 0 10px 25px rgba(16, 185, 129, 0.12);">
                <div style="font-size: 3.5rem; margin-bottom: 0.5rem;">✅</div>
                <div style="color: {verdict_ham_title}; font-size: 2rem; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 0.5rem;">NOT SPAM (LEGITIMATE)</div>
                <p style="color: {verdict_ham_sub}; font-size: 1.02rem; max-width: 520px; margin: 0 auto; line-height: 1.5;">
                    The machine learning model found this message to be consistent with 
                    <strong>normal, non-spam conversation</strong>.
                </p>
            </div>
        """, unsafe_allow_html=True)

    # Display original inspected message
    st.markdown(f"<p style='font-size: 0.9rem; font-weight: 600; color: {sub_color}; margin-bottom: -0.8rem;'>Analyzed Message:</p>", unsafe_allow_html=True)
    st.markdown(f'<div class="message-preview">"{result["message"]}"</div>', unsafe_allow_html=True)

    # Key metrics / stats
    st.markdown(f"""
        <div class="stats-container">
            <div class="stat-pill">
                <div class="stat-value">{result["spam_prob"] if is_spam else result["ham_prob"]}%</div>
                <div class="stat-label">Model Confidence</div>
            </div>
            <div class="stat-pill">
                <div class="stat-value">{result["word_count"]}</div>
                <div class="stat-label">Total Words</div>
            </div>
            <div class="stat-pill">
                <div class="stat-value">{result["char_count"]}</div>
                <div class="stat-label">Characters</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Safety recommendation callout
    if is_spam:
        st.error(
            "⚠️ **Safety Recommendation:** Do not click unexpected links, never share sensitive codes or banking passwords, and avoid responding to unknown senders."
        )
    else:
        st.success(
            "💡 **Good Practice:** While this message was marked safe, always remain vigilant when encountering unexpected requests for personal information."
        )

    st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)

    # Navigation actions
    col_home, col_check_again = st.columns([1, 1])

    with col_home:
        if st.button("🏠 Back to Home", use_container_width=True):
            go_to_page("home")

    with col_check_again:
        if st.button("🔄 Check Another Message", use_container_width=True, type="primary"):
            st.session_state.message_input = ""
            go_to_page("check")