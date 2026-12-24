import streamlit as st

from chatbot import find_answer, get_faqs


st.set_page_config(
    page_title="College FAQ Chatbot",
    page_icon="🎓",
    layout="wide",
)

# A little CSS makes the default Streamlit chat feel more like a finished app.
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #f5f8ff 0%, #fbfcff 55%, #f2f7f6 100%);
    }
    .main .block-container {
        max-width: 900px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    [data-testid="stChatMessage"] {
        background: rgba(255, 255, 255, 0.82);
        border: 1px solid #e8edf5;
        border-radius: 16px;
        padding: 0.8rem 1rem;
    }
    [data-testid="stChatInput"] {
        border-radius: 14px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🎓 College FAQ Chatbot")
st.caption("A friendly place to find answers to common college questions.")

try:
    faqs = get_faqs()
except (FileNotFoundError, ValueError) as error:
    st.error(f"Could not load the FAQ file: {error}")
    st.stop()

st.sidebar.header("About this chatbot")
st.sidebar.info(
    "This beginner project uses sample information only. "
    "Please replace it with details verified by your college before sharing it."
)

# Show the questions grouped by their category in the sidebar.
categories = {}
for faq in faqs:
    categories.setdefault(faq["category"], []).append(faq)

for category, category_faqs in categories.items():
    with st.sidebar.expander(category):
        for faq in category_faqs:
            st.markdown(f"- {faq['questions'][0]}")

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.sidebar.button("🧹 Clear chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

if not st.session_state.messages:
    with st.chat_message("assistant"):
        st.markdown(
            "Hello! 👋 I’m your College FAQ helper. Ask me about admissions, "
            "classes, exams, or campus facilities. What would you like to know?"
        )

# Redraw the conversation each time Streamlit refreshes the page.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

st.subheader("Try asking")
suggestions = [
    "What time does college start?",
    "How do I apply for admission?",
    "Is there a hostel?",
]
suggestion_columns = st.columns(len(suggestions))
for index, (column, suggestion) in enumerate(zip(suggestion_columns, suggestions)):
    if column.button(suggestion, key=f"suggestion_{index}", use_container_width=True):
        st.session_state.messages.append({"role": "user", "content": suggestion})
        st.session_state.messages.append(
            {"role": "assistant", "content": find_answer(suggestion, faqs)}
        )
        st.rerun()

question = st.chat_input("Type your question and press Enter...")
if question is not None:
    if not question.strip():
        st.warning("Please type a question before sending.")
    else:
        st.session_state.messages.append({"role": "user", "content": question})
        st.session_state.messages.append(
            {"role": "assistant", "content": find_answer(question, faqs)}
        )
        st.rerun()
