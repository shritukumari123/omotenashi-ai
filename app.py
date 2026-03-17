import streamlit as st
from agent import chat
from dotenv import load_dotenv
load_dotenv()

st.set_page_config(page_title="Omotenashi AI", page_icon="🍵", layout="wide")
st.title("🍵 おもてなし AI")
st.caption("Emotion-aware customer service — Japanese & English")

if "history" not in st.session_state:
    st.session_state.history = []
if "emotions" not in st.session_state:
    st.session_state.emotions = []
if "lang" not in st.session_state:
    st.session_state.lang = "Japanese 日本語"

with st.sidebar:
    st.markdown("### Language / 言語")
    lang = st.radio("Choose reply language",
                    ["Japanese 日本語", "English"], index=0)
    st.session_state.lang = lang

    st.divider()
    st.markdown("### Emotion / 感情")
    if st.session_state.emotions:
        last = st.session_state.emotions[-1]
        emoji_map = {"frustrated": "😤 Frustrated",
                     "confused": "😕 Confused",
                     "neutral": "😊 Neutral"}
        st.metric("Detected", emoji_map.get(last["emotion"], "😊"))
        st.progress(float(last["score"]))
        if last["emotion"] == "frustrated":
            st.error("Keigo mode 敬語")
        elif last["emotion"] == "confused":
            st.warning("Polite mode 丁寧語")
        else:
            st.success("Warm mode")

    st.divider()
    st.markdown("### Quick test")
    if "Japanese" in st.session_state.lang:
        samples = ["注文がまだ届いていません！",
                   "返品の方法を教えてください",
                   "配送日数はどのくらいですか？",
                   "ありがとうございました！"]
    else:
        samples = ["My order never arrived!",
                   "How do I return an item?",
                   "How long does shipping take?",
                   "Thank you so much!"]
    for s in samples:
        if st.button(s, use_container_width=True):
            st.session_state["quick"] = s
            st.rerun()

    st.divider()
    if st.button("Reset / リセット", use_container_width=True):
        st.session_state.history = []
        st.session_state.emotions = []
        st.rerun()

for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

quick = st.session_state.pop("quick", None)
placeholder = ("日本語でメッセージを入力..."
               if "Japanese" in st.session_state.lang
               else "Type your message here...")
user_input = st.chat_input(placeholder) or quick

if user_input:
    st.session_state.history.append(
        {"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)
    with st.chat_message("assistant"):
        with st.spinner("考え中... / Thinking..."):
            result = chat(
                user_message=user_input,
                history=st.session_state.history[:-1],
                lang_mode=st.session_state.lang
            )
        st.write(result["reply"])
        st.session_state.emotions.append(result["emotion"])
    st.session_state.history.append(
        {"role": "assistant", "content": result["reply"]})
    st.rerun()