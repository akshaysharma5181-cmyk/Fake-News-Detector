import streamlit as st
import joblib, requests, re, os
from langdetect import detect
from dotenv import load_dotenv
load_dotenv()

# -----------------------------
# Load ML Model
# -----------------------------
@st.cache_resource
def load_model():
    if not os.path.exists("vectorizer.jb") or not os.path.exists("lr_model.jb"):
        st.error("❌ Model files missing!")
        st.stop()
    return joblib.load("vectorizer.jb"), joblib.load("lr_model.jb")

vec, model = load_model()

# -----------------------------
# Utility Functions
# -----------------------------
def clean_query(q):
    q = re.sub(r"(aaj|taza|latest)", "", q.lower()).strip()
    return q + " news" if q else "latest news"

def detect_language(text):
    try: return "en" if detect(text)=="en" else "hi"
    except: return "hi"

def fake_real_check(news_text, lang="en"):
    verdict = model.predict(vec.transform([news_text]))[0]
    if lang=="en":
        return "✅ Real" if verdict==1 else "⚠️ Fake"
    else:
        return "✅ Sahi hai" if verdict==1 else "⚠️ Fake lag rahi hai"

# -----------------------------
# Streamlit Layout
# -----------------------------
st.set_page_config(page_title="🕵️ Fake News App", layout="centered")
st.markdown("<h1 style='text-align:center;'>🕵️ Fake News Detector</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:gray;'>Check fake/real news in Hindi, Hinglish or English</p>", unsafe_allow_html=True)
st.markdown("---")

# --- Manual CSV/ML News Check ---
manual_news = st.text_area("✍️ Paste news here...", height=120)
if st.button("Check News"):
    if manual_news.strip():
        lang = detect_language(manual_news)
        verdict = fake_real_check(manual_news, lang)
        # st.write(manual_news)
        st.success(verdict)
    else:
        st.warning("⚠️ Please paste news!")

st.markdown("---")

# --- Live News Search ---
query = st.text_input("🌍 Search live news...")
if st.button("Search News") and query.strip():
    try:
        search = clean_query(query)
        res = requests.get(
            "https://newsapi.org/v2/everything",
            params={
                "q": search,
                "apiKey": os.getenv("NEWS_API_KEY"),
                "pageSize": 1,
                "language": "en"
            }
        ).json()
        if res.get("articles"):
            news = res["articles"][0].get("description","") or res["articles"][0].get("title","")
            lang = detect_language(news)
            verdict = fake_real_check(news, lang)
            st.write(f"📰 {news}")
            st.success(verdict)
        else:
            st.warning("⚠️ No news found!")
    except:
        st.error("❌ News API not responding")

