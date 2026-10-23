import os
import streamlit as st
from datetime import datetime

from chat_manager import ChatManager
from llm_client import OllamaClient, PERSONA_PRESETS, DEFAULT_OLLAMA_HOST, load_config
from styles import CHATGPT_CUSTOM_CSS

# Load centralized JSON configuration
config_data = load_config()
settings = config_data.get("settings", {})

# Page configuration
st.set_page_config(
    page_title="ChatGPT - Local AI",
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
    st.session_state.ollama_host = settings.get("default_host", DEFAULT_OLLAMA_HOST)

if "ollama_client" not in st.session_state:
    st.session_state.ollama_client = OllamaClient(host=st.session_state.ollama_host)

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

if "temperature" not in st.session_state:
    st.session_state.temperature = float(settings.get("default_temperature", 0.7))

if "top_p" not in st.session_state:
    st.session_state.top_p = float(settings.get("default_top_p", 0.9))

# Dynamically check connection to reflect installed models immediately
conn_info = st.session_state.ollama_client.check_connection()
st.session_state.connection_info = conn_info

# ==========================================
# SIDEBAR: CHATGPT-STYLE SESSIONS & SETTINGS
# ==========================================
with st.sidebar:
    # App Title & Branding
    st.markdown(
        """
        <div style="display:flex; align-items:center; gap:10px; margin-bottom:18px;">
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
    st.markdown('<div class="new-chat-btn">', unsafe_allow_html=True)
    if st.button("➕  New chat", use_container_width=True, key="btn_new_chat"):
        new_sid = cm.create_session("New Chat")
        st.session_state.current_session_id = new_sid
        st.session_state.pending_prompt = None
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:0.75rem; text-transform:uppercase; letter-spacing:0.05em; color:#8e8e8e; font-weight:600; margin-bottom:6px;'>Recent Chats</p>", unsafe_allow_html=True)

    # Sessions List
    current_sid = st.session_state.current_session_id
    sessions = cm.list_sessions()

    for s in sessions:
        col_title, col_del = st.columns([0.82, 0.18])
        is_active = (s["id"] == current_sid)
        title_prefix = "● " if is_active else "  "
        title_display = title_prefix + (s["title"][:22] + ".." if len(s["title"]) > 22 else s["title"])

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
    if conn_info.get("online"):
        models_found = conn_info.get("models", [])
        if models_found:
            st.markdown(
                f'<div class="badge-online">🟢 Ollama Online ({len(models_found)} model{"s" if len(models_found) > 1 else ""})</div>',
                unsafe_allow_html=True
            )
            available_models = models_found + ["🎭 Demo / Simulator Mode"]
        else:
            st.markdown(
                '<div class="badge-online">🟢 Ollama Online (0 models downloaded)</div>',
                unsafe_allow_html=True
            )
            available_models = ["🎭 Demo / Simulator Mode (No models downloaded)", "llama3.2:latest"]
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
            "deepseek-r1:latest"
        ]

    # Pre-select previous selection if valid, else default to first installed model
    default_idx = 0
    if "selected_model" in st.session_state and st.session_state.selected_model in available_models:
        default_idx = available_models.index(st.session_state.selected_model)

    selected_model = st.selectbox(
        "AI Model",
        options=available_models,
        index=default_idx,
        help="Select local model from Ollama, or use Demo Simulator Mode."
    )
    st.session_state.selected_model = selected_model

    # Persona / System Prompt Selector
    persona_options = list(PERSONA_PRESETS.keys())
    persona_choice = st.selectbox(
        "Persona & Style",
        options=persona_options,
        index=0
    )
    st.session_state.selected_persona = persona_choice

    if persona_choice == "🛠️ Custom System Prompt":
        system_prompt = st.text_area(
            "Custom Instructions",
            value="You are a helpful AI assistant.",
            height=90
        )
    else:
        system_prompt = PERSONA_PRESETS[persona_choice]

    # Model Downloader / Manager Expander
    with st.expander("📥 Download / Pull Models"):
        st.markdown("<p style='font-size:0.82rem; color:#a0a0a0;'>Pull new models directly into Ollama:</p>", unsafe_allow_html=True)
        model_to_pull = st.text_input("Model Name", value="deepseek-r1:1.5b", help="e.g. llama3.2, mistral, deepseek-r1:1.5b, phi3")
        if st.button("🚀 Pull Model into Ollama", use_container_width=True):
            if model_to_pull.strip():
                progress_placeholder = st.empty()
                progress_placeholder.info(f"Downloading `{model_to_pull}`... Please wait.")
                has_error = False
                last_status = ""
                for update in st.session_state.ollama_client.pull_model(model_to_pull.strip()):
                    last_status = update.get("status", "")
                    if update.get("error"):
                        has_error = True
                        progress_placeholder.error(f"❌ {last_status}")
                        break
                    progress_placeholder.text(f"Status: {last_status}")
                if not has_error:
                    progress_placeholder.success(f"Model `{model_to_pull}` ready!")
                    st.session_state.selected_model = model_to_pull.strip()
                    st.rerun()

    # Advanced Settings Expander
    with st.expander("⚙️ Advanced Parameters"):
        temp_val = st.slider("Temperature (Creativity)", 0.0, 1.5, st.session_state.temperature, 0.05, key="slider_temperature")
        st.session_state.temperature = temp_val
        top_p_val = st.slider("Top-P", 0.1, 1.0, st.session_state.top_p, 0.05, key="slider_top_p")
        st.session_state.top_p = top_p_val
        host_input = st.text_input("Ollama Host", value=st.session_state.ollama_host)
        
        if st.button("🔄 Refresh / Test Ollama", use_container_width=True):
            st.session_state.ollama_host = host_input
            st.session_state.ollama_client = OllamaClient(host=host_input)
            st.rerun()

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
col_h1, col_h2 = st.columns([0.72, 0.28])
with col_h1:
    model_name = st.session_state.get("selected_model", "Default")
    st.markdown(
        f"""
        <div style="display:flex; align-items:center; gap:8px; margin-bottom:12px;">
            <span style="font-size:1.15rem; font-weight:600; color:#ffffff;">{current_session.get('title', 'New Chat')}</span>
            <span style="font-size:0.75rem; background:#2a2a2a; color:#10a37f; padding:2px 8px; border-radius:10px; border:1px solid rgba(16,163,127,0.3); font-weight:500;">{model_name}</span>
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
                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M12 2a10 10 0 0 0-10 10c0 4.42 2.87 8.17 6.84 9.5.5.08.66-.23.66-.5v-1.69c-2.77.6-3.36-1.34-3.36-1.34-.46-1.16-1.11-1.47-1.11-1.47-.91-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.87 1.52 2.34 1.07 2.91.83.1-.65.35-1.09.63-1.34-2.22-.25-4.55-1.11-4.55-4.92 0-1.11.38-2 1.03-2.71-.1-.25-.45-1.29.1-2.64 0 0 .84-.27 2.75 1.02.79-.22 1.65-.33 2.5-.33.85 0 1.71.11 2.5.33 1.91-1.29 2.75-1.02 2.75-1.02.55 1.35.2 2.39.1 2.64.65.71 1.03 1.6 1.03 2.71 0 3.82-2.34 4.66-4.57 4.91.36.31.69.92.69 1.85V21c0 .27.16.59.67.5C19.14 20.16 22 16.42 22 12A10 10 0 0 0 12 2z"></path>
                </svg>
            </div>
            <h1>What can I help with today?</h1>
            <p>Ask anything, brainstorm ideas, write code, or analyze problems using local private AI.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    starter_cards = config_data.get("starter_cards", [])
    card_c1, card_c2 = st.columns(2)
    for idx, card in enumerate(starter_cards):
        target_col = card_c1 if idx % 2 == 0 else card_c2
        title = card.get("title", "")
        prompt_text = card.get("prompt", "")
        with target_col:
            st.markdown('<div class="prompt-card">', unsafe_allow_html=True)
            if st.button(f"{title}\n\n{prompt_text}", key=f"card_{idx}", use_container_width=True):
                st.session_state.pending_prompt = prompt_text
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

# ------------------------------------------
# RENDER CHAT HISTORY
# ------------------------------------------
for msg in messages:
    role = msg.get("role", "user")
    content = msg.get("content", "")
    with st.chat_message(role):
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
    with st.chat_message("user"):
        st.markdown(user_input)

    # 2. Stream assistant response
    with st.chat_message("assistant"):
        model_to_use = st.session_state.get("selected_model", "")
        stream_generator = st.session_state.ollama_client.stream_chat(
            messages=cm.get_messages(current_sid),
            model=model_to_use,
            system_prompt=system_prompt,
            temperature=st.session_state.get("temperature", 0.7),
            top_p=st.session_state.get("top_p", 0.9)
        )
        full_response = st.write_stream(stream_generator)

    # 3. Save assistant message
    cm.add_message(current_sid, "assistant", full_response)
    st.rerun()
