import streamlit as st
from groq import Groq

# Page setup
st.set_page_config(page_title="CYBER CHAT BOT", layout="centered")

# Helper function to remove non-ASCII characters
def safe_string(text: str) -> str:
    return "".join(c for c in text if ord(c) < 128)

# Initialize session state
if "api_set" not in st.session_state:
    st.session_state.api_set = False

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I am your Cybersecurity assistant. Ask me anything about ethical hacking, Linux, networking, and security tools."}
    ]

# Step 1: API key input
if not st.session_state.api_set:
    st.title("Cybersecurity Chatbot 🛡️")
    st.write("Enter your Groq API key to start chatting.")

    with st.form("api_form"):
        groq_api = st.text_input("Groq API Key:", type="password")
        submit = st.form_submit_button("Submit")

    if submit and groq_api:
        clean_api_key = safe_string(groq_api.strip())
        try:
            client = Groq(api_key=clean_api_key)
            st.session_state.api_set = True
            st.session_state.client = client
            st.success("API key set! Redirecting to chat...")
            st.rerun()
        except Exception as e:
            st.error(f"Invalid API key or error: {e}")

# Step 2: Chat interface
else:
    client = st.session_state.client

    # Chat settings
    model = "llama-3.3-70b-versatile"
    temperature = 0.6
    max_tokens = 500

    # Custom CSS for chat bubbles with black text
    st.markdown(
        """
        <style>
        .chat-container {
            max-width: 700px;
            margin: auto;
            padding-bottom: 20px;
        }
        .user-msg {
            background-color: #DCF8C6;
            color: black;           /* Text color */
            padding: 10px 15px;
            border-radius: 20px;
            text-align: right;
            margin: 5px 0;
            float: right;
            clear: both;
        }
        .assistant-msg {
            background-color: #F1F0F0;
            color: black;           /* Text color */
            padding: 10px 15px;
            border-radius: 20px;
            text-align: left;
            margin: 5px 0;
            float: left;
            clear: both;
        }
        .chat-header {
            text-align: center;
            font-weight: bold;
            font-size: 24px;
            margin-bottom: 15px;
            color: blue;           /* Header text color */
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # Header
    st.markdown('<div class="chat-header">Cybersecurity Chatbot 🛡️</div>', unsafe_allow_html=True)

    # Display chat history
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f'<div class="user-msg">{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="assistant-msg">{msg["content"]}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Generate assistant response
    def generate_groq_response(prompt: str) -> str:
        system_prompt = (
            "You are a highly knowledgeable cybersecurity expert. "
            "Provide safe, ethical, and educational guidance to the user. "
            "Avoid any illegal or unsafe instructions."
        )
        chat_completion = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": safe_string(system_prompt)}] +
                     [{"role": m["role"], "content": safe_string(m["content"])} for m in st.session_state.messages],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return chat_completion.choices[0].message.content

    # Chat input
    user_input = st.chat_input("Type your question here...")

    if user_input:
        # Append user message
        st.session_state.messages.append({"role": "user", "content": user_input})

        # Generate response
        response = generate_groq_response(user_input)
        st.session_state.messages.append({"role": "assistant", "content": response})

        # Rerun to update chat with styling
        st.rerun()
