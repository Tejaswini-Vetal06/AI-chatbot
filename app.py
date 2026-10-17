import os
import streamlit as st
from datetime import datetime

from chat_manager import ChatManager
from llm_client import OllamaClient, PERSONA_PRESETS, DEFAULT_OLLAMA_HOST
from styles import CHATGPT_CUSTOM_CSS

# Page configuration
st.set_page_config(
    page_title="ChatGPT",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject custom ChatGPT dark mode styling
st.markdown(CHATGPT_CUSTOM_CSS, unsafe_allow_html=True)

# Initialize Session State
if "chat_manager" not in st.session_state:
    st.session_state.chat_manager = ChatManager()

cm: ChatManager = st.session_state.chat_manager

# Ensure at least one session exists
sessions = cm.list_sessions()
if not sessions:
    new_id = cm.create_session("New Chat")
    st.session_state.current_session_id = new_id
    sessions = cm.list_sessions()
elif "current_session_id" not in st.session_state or not cm.get_session(st.session_state.current_session_id):
    st.session_state.current_session_id = sessions[0]["id"]

if "ollama_host" not in st.session_state:
    st.session_state.ollama_host = DEFAULT_OLLAMA_HOST

if "ollama_client" not in st.session_state:
    st.session_state.ollama_client = OllamaClient(host=st.session_state.ollama_host)

if "connection_info" not in st.session_state:
    st.session_state.connection_info = st.session_state.ollama_client.check_connection()

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# ==========================================
# SIDEBAR: CHATGPT-STYLE SESSIONS & SETTINGS
# ==========================================
with st.sidebar:
    # App Title & Branding
    st.markdown(
        """
        <div style="display:flex; align-items:center; gap:10px; margin-bottom:15px;">
            <div style="width:34px; height:34px; border-radius:50%; background:#10a37f; display:flex; align-items:center; justify-content:center; color:white; font-size:18px; font-weight:bold;">
                ⚡
            </div>
            <div>
                <span style="font-size:1.15rem; font-weight:700; color:#ececec;">ChatGPT</span>
                <span style="font-size:0.75rem; color:#10a37f; margin-left:6px; font-weight:600; background:rgba(16,163,127,0.15); padding:2px 6px; border-radius:6px;">Local AI</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # "+ New Chat" Button
    if st.button("➕  New chat", use_container_width=True, key="btn_new_chat"):
        new_sid = cm.create_session("New Chat")
        st.session_state.current_session_id = new_sid
        st.session_state.pending_prompt = None
        st.rerun()

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:0.75rem; text-transform:uppercase; letter-spacing:0.05em; color:#8e8e8e; font-weight:600; margin-bottom:6px;'>Recent Chats</p>", unsafe_allow_html=True)

    # Sessions List
    current_sid = st.session_state.current_session_id
    sessions = cm.list_sessions()

    for s in sessions:
        col_title, col_del = st.columns([0.82, 0.18])
        is_active = (s["id"] == current_sid)
        title_prefix = "● " if is_active else "  "
        title_display = title_prefix + (s["title"][:24] + ".." if len(s["title"]) > 24 else s["title"])

        with col_title:
            if st.button(
                title_display,
                key=f"sess_{s['id']}",
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):
                st.session_state.current_session_id = s["id"]
                st.session_state.pending_prompt = None
                st.rerun()

        with col_del:
            if st.button("🗑️", key=f"del_{s['id']}", help="Delete chat"):
                cm.delete_session(s["id"])
                remaining = cm.list_sessions()
                if remaining:
                    st.session_state.current_session_id = remaining[0]["id"]
                else:
                    st.session_state.current_session_id = cm.create_session("New Chat")
                st.rerun()

    st.divider()

    # Model & Connection Configuration
    conn = st.session_state.connection_info
    if conn.get("online"):
        st.markdown(
            f'<div class="badge-online">🟢 Ollama Online ({len(conn.get("models", []))} models)</div>',
            unsafe_allow_html=True
        )
        available_models = conn.get("models", [])
        if not available_models:
            available_models = ["🎭 Demo / Simulator Mode (No models downloaded)"]
        else:
            available_models = available_models + ["🎭 Demo / Simulator Mode"]
    else:
        st.markdown(
            '<div class="badge-demo">🟠 Demo Simulator Mode (Ollama Offline)</div>',
            unsafe_allow_html=True
        )
        available_models = [
            "🎭 Demo Mode (Local Simulator)",
            "llama3.2:latest",
            "llama3:latest",
            "mistral:latest",
            "deepseek-r1:latest",
            "phi3:latest"
        ]

    selected_model = st.selectbox(
        "AI Model",
        options=available_models,
        index=0,
        help="Select local model from Ollama, or use Demo Simulator Mode."
    )
    st.session_state.selected_model = selected_model

    # Persona / System Prompt Selector
    persona_choice = st.selectbox(
        "Persona & Style",
        options=list(PERSONA_PRESETS.keys()),
        index=0
    )
    st.session_state.selected_persona = persona_choice

    if persona_choice == "🛠️ Custom System Prompt":
        system_prompt = st.text_area(
            "Custom Instructions",
            value="You are a helpful AI assistant.",
            height=100
        )
    else:
        system_prompt = PERSONA_PRESETS[persona_choice]

    # Advanced Settings Expander
    with st.expander("⚙️ Advanced Parameters"):
        temperature = st.slider("Temperature (Creativity)", 0.0, 1.5, 0.7, 0.05)
        top_p = st.slider("Top-P", 0.1, 1.0, 0.9, 0.05)
        host_input = st.text_input("Ollama Host", value=st.session_state.ollama_host)
        
        if st.button("🔄 Refresh / Test Ollama", use_container_width=True):
            st.session_state.ollama_host = host_input
            st.session_state.ollama_client = OllamaClient(host=host_input)
            st.session_state.connection_info = st.session_state.ollama_client.check_connection()
            st.rerun()

    # Quick Setup / Ollama Guide
    with st.expander("📖 Ollama Setup Guide"):
        st.markdown(
            """
            **How to run offline models:**
            1. Download & install from [ollama.com](https://ollama.com) (or `winget install Ollama.Ollama`).
            2. Open terminal and run:
               ```bash
               ollama run llama3.2
               ```
            3. Click **Refresh / Test Ollama** above!
            """
        )

    # Session Actions
    current_session = cm.get_session(current_sid)
    if current_session:
        export_md = cm.export_as_markdown(current_sid)
        st.download_button(
            label="📥 Export Chat (Markdown)",
            data=export_md,
            file_name=f"chat_{current_sid[:8]}.md",
            mime="text/markdown",
            use_container_width=True
        )

# ==========================================
# MAIN CHAT AREA
# ==========================================
current_session = cm.get_session(st.session_state.current_session_id)
if not current_session:
    current_sid = cm.create_session("New Chat")
    st.session_state.current_session_id = current_sid
    current_session = cm.get_session(current_sid)

messages = current_session.get("messages", [])

# Top Bar Header
col_h1, col_h2 = st.columns([0.7, 0.3])
with col_h1:
    model_name = st.session_state.get("selected_model", "Default")
    st.markdown(
        f"""
        <div style="display:flex; align-items:center; gap:8px; margin-bottom:12px;">
            <span style="font-size:1.15rem; font-weight:600; color:#ffffff;">{current_session.get('title', 'New Chat')}</span>
            <span style="font-size:0.75rem; background:#2f2f2f; color:#a0a0a0; padding:2px 8px; border-radius:10px; border:1px solid rgba(255,255,255,0.08);">{model_name}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

with col_h2:
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        if st.button("✏️ Rename", key="btn_rename_prompt", use_container_width=True):
            st.session_state.show_rename_input = not st.session_state.get("show_rename_input", False)
    with col_c2:
        if st.button("🧹 Clear", key="btn_clear_curr", use_container_width=True, help="Clear this chat"):
            cm.delete_session(current_sid)
            new_id = cm.create_session("New Chat")
            st.session_state.current_session_id = new_id
            st.rerun()

if st.session_state.get("show_rename_input", False):
    rename_cols = st.columns([0.8, 0.2])
    with rename_cols[0]:
        new_title_val = st.text_input("New Chat Title", value=current_session.get("title", ""), label_visibility="collapsed")
    with rename_cols[1]:
        if st.button("Save", key="btn_save_title", use_container_width=True):
            if new_title_val.strip():
                cm.update_session_title(current_sid, new_title_val)
                st.session_state.show_rename_input = False
                st.rerun()

# ------------------------------------------
# EMPTY STATE: CHATGPT WELCOME & PROMPT CARDS
# ------------------------------------------
if not messages:
    st.markdown(
        """
        <div class="chatgpt-hero">
            <div class="chatgpt-logo-badge">
                <svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M12 2a10 10 0 0 0-10 10c0 4.42 2.87 8.17 6.84 9.5.5.08.66-.23.66-.5v-1.69c-2.77.6-3.36-1.34-3.36-1.34-.46-1.16-1.11-1.47-1.11-1.47-.91-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.87 1.52 2.34 1.07 2.91.83.1-.65.35-1.09.63-1.34-2.22-.25-4.55-1.11-4.55-4.92 0-1.11.38-2 1.03-2.71-.1-.25-.45-1.29.1-2.64 0 0 .84-.27 2.75 1.02.79-.22 1.65-.33 2.5-.33.85 0 1.71.11 2.5.33 1.91-1.29 2.75-1.02 2.75-1.02.55 1.35.2 2.39.1 2.64.65.71 1.03 1.6 1.03 2.71 0 3.82-2.34 4.66-4.57 4.91.36.31.69.92.69 1.85V21c0 .27.16.59.67.5C19.14 20.16 22 16.42 22 12A10 10 0 0 0 12 2z"></path>
                </svg>
            </div>
            <h1>What can I help with today?</h1>
            <p>Ask anything, brainstorm ideas, write code, or analyze problems using local private AI.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    card_c1, card_c2 = st.columns(2)
    card_prompts = [
        ("💡 Explain quantum computing", "Explain qubits and superposition in simple terms for a beginner", card_c1, "card_1"),
        ("🐍 Python Web Scraper", "Write a clean Python script using requests and BeautifulSoup to scrape news headlines", card_c2, "card_2"),
        ("🚀 Optimize a SQL Query", "How do I optimize slow SQL queries with indexes and execution plans?", card_c1, "card_3"),
        ("📝 Professional Email", "Draft a polite, professional follow-up email to a client after a proposal", card_c2, "card_4")
    ]

    for title, prompt_text, col, key in card_prompts:
        with col:
            if st.button(f"{title}\n\n_{prompt_text}_", key=key, use_container_width=True):
                st.session_state.pending_prompt = prompt_text
                st.rerun()

# ------------------------------------------
# RENDER CHAT HISTORY
# ------------------------------------------
for msg in messages:
    role = msg.get("role", "user")
    content = msg.get("content", "")
    avatar = "👤" if role == "user" else "⚡"
    with st.chat_message(role, avatar=avatar):
        st.markdown(content)

# ------------------------------------------
# PROCESS USER INPUT / STREAMING
# ------------------------------------------
user_input = st.chat_input("Message ChatGPT...")
if st.session_state.pending_prompt:
    user_input = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if user_input:
    # 1. Store and display user message
    cm.add_message(current_sid, "user", user_input)
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)

    # 2. Stream assistant response
    with st.chat_message("assistant", avatar="⚡"):
        model_to_use = st.session_state.get("selected_model", "")
        stream_generator = st.session_state.ollama_client.stream_chat(
            messages=cm.get_messages(current_sid),
            model=model_to_use,
            system_prompt=system_prompt,
            temperature=temperature if "temperature" in locals() else 0.7,
            top_p=top_p if "top_p" in locals() else 0.9
        )
        full_response = st.write_stream(stream_generator)

    # 3. Save assistant message
    cm.add_message(current_sid, "assistant", full_response)
    st.rerun()
