"""Minimal dark Streamlit chat UI for Student Performance Advisor."""
from uuid import uuid4

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

from agent.graph import build_graph


st.set_page_config(page_title="رفيق الدراسة", page_icon="🎓", layout="wide")
st.markdown(
    """
    <style>
    html, body, [class*="stApp"] { font-family: "Segoe UI", Tahoma, sans-serif; }
    [data-testid="stAppViewContainer"] { background:#101216; color:#eceef2; }
    [data-testid="stHeader"] { background:transparent; }
    #MainMenu, footer { visibility:hidden; }
    [data-testid="stSidebar"] { background:#15181e; border-right:1px solid #252932; }
    [data-testid="stSidebar"] > div:first-child { padding:1.3rem 1rem; }
    [data-testid="stMainBlockContainer"] { max-width:940px; padding:2rem 2rem 7rem; }
    .brand { color:#f2f3f5; font-size:20px; font-weight:700; margin:4px 0 2px; }
    .muted { color:#9299a7; font-size:13px; }
    .section-label { color:#858d9b; font-size:12px; margin:22px 0 8px; }
    [data-testid="stSidebar"] [data-testid="stButton"] button {
      color:#d9dce2; background:transparent; border:1px solid transparent;
      border-radius:9px; text-align:right; min-height:40px;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] button:hover {
      background:#20242c; border-color:#303540;
    }
    .welcome { text-align:center; margin:14vh auto 2rem; }
    .welcome h1 { color:#f4f5f7; font-size:36px; font-weight:650; margin-bottom:8px; }
    .welcome p { color:#9aa1ae; font-size:15px; margin:0; }
    [data-testid="stMainBlockContainer"] [data-testid="stButton"] button {
      color:#e7e9ee !important; background:#1a1d23 !important;
      border:1px solid #2b3039 !important; border-radius:10px;
      min-height:46px; font-size:13px; font-weight:500;
    }
    [data-testid="stMainBlockContainer"] [data-testid="stButton"] button:hover {
      background:#22262e !important; border-color:#414753 !important;
    }
    [data-testid="stChatMessage"] { background:#171a20; border:1px solid #252932;
      border-radius:12px; padding:1rem 1.1rem; margin:.8rem 0; }
    [data-testid="stChatMessageContent"] { direction:rtl; text-align:right; color:#e5e7ec; line-height:1.8; }
    [data-testid="stBottomBlockContainer"] { background:#101216 !important; }
    div:has(> [data-testid="stBottomBlockContainer"]) { background:#101216 !important; }
    [data-testid="stChatInput"] { max-width:900px; margin:0 auto; }
    [data-testid="stChatInput"] > div { background:#1a1d23 !important;
      border:1px solid #303540; border-radius:12px; box-shadow:none; }
    [data-testid="stChatInput"] textarea { direction:rtl; text-align:right;
      color:#f0f1f4 !important; background:#1a1d23 !important; border:0;
      box-shadow:none; min-height:58px; padding:14px 16px; }
    [data-testid="stChatInput"] textarea::placeholder { color:#8c94a3 !important; opacity:1; }
    [data-testid="stChatInput"] button { color:#fff !important; background:#343a46 !important; border-radius:8px !important; }
    .footer-note { color:#707887; text-align:center; font-size:11px; margin-top:12px; }
    @media (max-width:700px) {
      [data-testid="stMainBlockContainer"] { padding:1rem 1rem 6rem; }
      .welcome { margin:8vh auto 1.5rem; }
      .welcome h1 { font-size:28px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "thread_id" not in st.session_state:
    st.session_state.thread_id = "chat-" + uuid4().hex
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

with st.sidebar:
    st.markdown('<div class="brand">🎓 رفيق الدراسة</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted">مساعدك الأكاديمي</div>', unsafe_allow_html=True)
    st.write("")
    st.button("＋  محادثة جديدة", key="new_chat", use_container_width=True,
              on_click=lambda: st.session_state.update(thread_id="chat-" + uuid4().hex))
    st.markdown('<div class="section-label">ابدأ من هنا</div>', unsafe_allow_html=True)
    if st.button("توقّع أدائي", key="nav_prediction", use_container_width=True):
        st.session_state.pending_prompt = "ساعدني أتوقع أدائي الدراسي. اسألني عن البيانات المطلوبة."
    if st.button("نصيحة للمذاكرة", key="nav_study", use_container_width=True):
        st.session_state.pending_prompt = "اقترح لي طريقة مذاكرة مناسبة من أدلة المشروع."
    if st.button("متطلبات مادة", key="nav_courses", use_container_width=True):
        st.session_state.pending_prompt = "اعرض لي متطلبات ومصادر مادة Artificial Intelligence."
    st.divider()
    st.caption("لا تكتب بيانات شخصية حساسة.")

try:
    if "advisor_graph" not in st.session_state:
        st.session_state.advisor_graph = build_graph()
    graph = st.session_state.advisor_graph
except Exception as exc:
    st.error(f"تعذر تشغيل المساعد: {exc}")
    st.info("راجع OPENROUTER_API_KEY في ملف .env ثم أعد تشغيل التطبيق.")
    st.stop()

config = {"configurable": {"thread_id": st.session_state.thread_id}}
snapshot = graph.get_state(config)
messages = snapshot.values.get("messages", []) if snapshot.values else []

if not messages:
    st.markdown(
        '<div class="welcome"><h1>أهلًا، نذاكر إيه النهارده؟</h1>'
        '<p>اسأل عن أدائك، طرق المذاكرة، أو متطلبات المواد.</p></div>',
        unsafe_allow_html=True,
    )
    columns = st.columns(3)
    shortcuts = [
        ("توقّع أدائي الدراسي", "ساعدني أتوقع أدائي الدراسي. اسألني عن البيانات المطلوبة."),
        ("ساعدني أركز في المذاكرة", "ساعدني أركز في المذاكرة وابحث في الأدلة عن نصائح مناسبة."),
        ("متطلبات مادة AI", "ابحث عن مادة Artificial Intelligence ومتطلباتها ومصادرها."),
    ]
    for index, (label, prompt_text) in enumerate(shortcuts):
        with columns[index]:
            if st.button(label, key=f"shortcut_{index}", use_container_width=True):
                st.session_state.pending_prompt = prompt_text
                st.rerun()

for message in messages:
    if isinstance(message, HumanMessage):
        with st.chat_message("user", avatar="🧑‍🎓"):
            st.markdown(message.content)
    elif isinstance(message, AIMessage) and message.content:
        with st.chat_message("assistant", avatar="✨"):
            st.markdown(message.content if isinstance(message.content, str) else str(message.content))

typed_prompt = st.chat_input("اكتب سؤالك هنا…")
prompt = st.session_state.pending_prompt or typed_prompt
if prompt:
    st.session_state.pending_prompt = None
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(prompt)
    try:
        with st.chat_message("assistant", avatar="✨"):
            with st.spinner("بجهز لك إجابة…"):
                result = graph.invoke(
                    {"messages": [HumanMessage(content=prompt)], "iterations": 0},
                    config=config,
                )
            answer = next(
                (m for m in reversed(result["messages"]) if isinstance(m, AIMessage) and m.content),
                None,
            )
            if answer:
                st.markdown(answer.content if isinstance(answer.content, str) else str(answer.content))
            else:
                st.markdown("ماقدرتش أجهز إجابة واضحة. جرّب توضح سؤالك.")
    except Exception as exc:
        detail = str(exc)
        if "401" in detail or "Authentication" in detail:
            st.error("مفتاح OpenRouter غير مقبول. راجع OPENROUTER_API_KEY في ملف .env.")
        elif "WinError 10061" in detail or "Connection error" in detail:
            st.error("تعذر الاتصال بـOpenRouter. تحقق من اتصال الإنترنت أو إعدادات الشبكة.")
        else:
            st.error(f"حصل خطأ أثناء معالجة السؤال: {detail}")

st.markdown('<div class="footer-note">رفيق الدراسة</div>', unsafe_allow_html=True)
