from hf import generate_response
import io
import streamlit as st

CSS = """
<style>
.history-wrap {max-height:420px; overflow-y:auto; padding-right:6px;}
.qa-card{
    border: 1px solid #e6e6e6;
    background: #ffffff;
    border-radius: 10px;
    padding: 14px 16px;
    margin: 10px 0;
    box-shadow: 0 1px 2px rgba(0,0,0,0.04);
}
.q{font-weight:700;color:#0a6ebd; margin-bottom:8px;}
.a{white-space:pre-wrap; color:#333; line-height:1.5;}
</style>
"""

def export_bytes(history):
    text = "".join([
        f"Q{i}: {h['question']}\nA{i}: {h['answer']}\n\n"
        for i, h in enumerate(history, 1)
    ])
    return io.BytesIO(text.encode("utf-8"))

def build_role_prompt(role, question):
    if role == "Teacher":
        return f"You are a helpful teacher. Explain clearly and step-by-step.\n\nQuestion: {question}"
    elif role == "Subject Expert":
        return f"You are a subject expert. Provide detailed and technical explanation.\n\nQuestion: {question}"
    elif role == "Journalist":
        return f"You are a journalist. Write in an engaging and reader-friendly tone.\n\nQuestion: {question}"
    elif role == "Student":
        return f"You are a student explaining to a friend. Keep it simple and relatable.\n\nQuestion: {question}"
    else:
        return question

def setup_ui():
    st.set_page_config(page_title="AI Teaching Assistant", layout="centered")
    st.title("AI Teaching Assistant (Role-Based)")
    st.write("Select a role and ask any academic question.")
    st.session_state.setdefault("history", [])
    role = st.selectbox(
        "Choose explanation style:",
        ["Teacher", "Subject Expert", "Journalist", "Student", "Neutral"]
    )

    temperature = st.slider(
        "Creativity Level",
        0.1, 1.0, 0.3, 0.1
    )

    col_clear, col_export = st.columns([1, 2])

    with col_clear:
        if st.button("CLEAR CONVERSATION"):
            st.session_state.history = []
            st.rerun()

    with col_export:
        if st.session_state.history:
            st.download_button(
                label="Export Chat History",
                data=export_bytes(st.session_state.history),
                file_name="AI_teaching_assistant_conversation.txt",
                mime="text/plain"
            )
    user_input = st.text_input("Enter your question here:")
    if st.button("Ask"):
        q = user_input.strip()

        if q:
            role_prompt = build_role_prompt(role, q)

            with st.spinner("Generating AI response..."):
                answer = generate_response(role_prompt, temperature=temperature)

            st.session_state.history.insert(
                0,
                {"question": q, "answer": answer, "role": role}
            )

            st.rerun()
        else:
            st.warning("Please enter a question before clicking Ask.")

    st.markdown("### Conversation History")
    st.markdown(CSS, unsafe_allow_html=True)

    cards = []
    for i, h in enumerate(st.session_state.history, 1):
        cards.append(
            f'''
            <div class="qa-card">
                <div class="q">Q{i} ({h["role"]}): {h["question"]}</div>
                <div class="a">{h["answer"]}</div>
            </div>
            '''
        )

    st.markdown(
        '<div class="history-wrap">' + "".join(cards) + "</div>",
        unsafe_allow_html=True
    )

def main():
    setup_ui()

if __name__ == "__main__":
    main()
