CHATGPT_CUSTOM_CSS = """
<style>
/* Import Inter Font */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
}

/* App Background & Typography */
.stApp, .stAppViewContainer, .stMain {
    background-color: #212121 !important;
    color: #ececec !important;
}

/* Centered Reading Width for ChatGPT Layout */
.main .block-container {
    max-width: 820px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 7rem !important;
    margin: 0 auto !important;
}

/* Header Bar */
header[data-testid="stHeader"] {
    background: transparent !important;
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background-color: #171717 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem !important;
}

/* General Button Styling */
button {
    border-radius: 8px !important;
    transition: all 0.2s ease !important;
}

/* Sidebar New Chat Button */
.new-chat-btn button {
    background-color: #2f2f2f !important;
    color: #ececec !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    font-weight: 600 !important;
    border-radius: 8px !important;
    padding: 0.55rem 1rem !important;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2) !important;
}
.new-chat-btn button:hover {
    background-color: #383838 !important;
    border-color: rgba(255, 255, 255, 0.3) !important;
    color: #ffffff !important;
}

/* Chat History Session Buttons */
div[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] button[kind="secondary"] {
    background-color: transparent !important;
    color: #b4b4b4 !important;
    border: none !important;
    text-align: left !important;
    font-size: 0.88rem !important;
    padding: 0.4rem 0.6rem !important;
}
div[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] button[kind="secondary"]:hover {
    background-color: #212121 !important;
    color: #ffffff !important;
}

div[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] button[kind="primary"] {
    background-color: #212121 !important;
    color: #ffffff !important;
    border: 1px solid rgba(255, 255, 255, 0.18) !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    padding: 0.4rem 0.6rem !important;
}

/* Chat Message Styling */
div[data-testid="stChatMessage"] {
    padding: 1.1rem 1.4rem !important;
    border-radius: 12px !important;
    margin-bottom: 0.85rem !important;
    line-height: 1.6 !important;
    font-size: 0.98rem !important;
    background-color: transparent !important;
}

/* User Message: Rounded dark bubble aligned right */
div[data-testid="stChatMessage"]:nth-child(even) {
    background-color: #2f2f2f !important;
    border: 1px solid rgba(255, 255, 255, 0.06) !important;
    border-radius: 18px 18px 4px 18px !important;
}

/* Assistant Message: Clean background with subtle left border */
div[data-testid="stChatMessage"]:nth-child(odd) {
    background-color: transparent !important;
    border-left: 2px solid #10a37f !important;
    border-radius: 4px 18px 18px 18px !important;
}

/* Sticky Centered Chat Input */
div[data-testid="stChatInput"] {
    position: fixed !important;
    bottom: 0 !important;
    left: 0 !important;
    right: 0 !important;
    margin: 0 auto !important;
    max-width: 820px !important;
    padding: 1rem 1rem 1.5rem 1rem !important;
    background: linear-gradient(180deg, rgba(33,33,33,0) 0%, #212121 35%) !important;
    z-index: 99 !important;
}

div[data-testid="stChatInput"] > div {
    background-color: #2f2f2f !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    border-radius: 26px !important;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35) !important;
    transition: all 0.2s ease !important;
}

div[data-testid="stChatInput"] > div:focus-within {
    border-color: #10a37f !important;
    box-shadow: 0 0 0 2px rgba(16, 163, 127, 0.25), 0 4px 24px rgba(0, 0, 0, 0.45) !important;
}

div[data-testid="stChatInput"] textarea {
    color: #ececec !important;
    font-size: 0.98rem !important;
}

/* Code block enhancements */
pre {
    background-color: #171717 !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 8px !important;
    padding: 1rem !important;
}

code {
    color: #61afef !important;
    font-family: 'Consolas', 'Fira Code', monospace !important;
}

/* ChatGPT Welcome Hero */
.chatgpt-hero {
    text-align: center;
    padding: 3rem 1rem 1.5rem 1rem;
    animation: fadeIn 0.3s ease-in-out;
}

.chatgpt-logo-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 60px;
    height: 60px;
    border-radius: 50%;
    background: linear-gradient(135deg, #10a37f 0%, #177359 100%);
    box-shadow: 0 6px 20px rgba(16, 163, 127, 0.35);
    margin-bottom: 1.25rem;
}

.chatgpt-hero h1 {
    font-size: 2rem;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 0.4rem;
}

.chatgpt-hero p {
    color: #a0a0a0;
    font-size: 0.98rem;
    max-width: 520px;
    margin: 0 auto;
}

/* Starter Prompt Card Buttons */
.prompt-card button {
    background-color: #2a2a2a !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 12px !important;
    padding: 0.85rem 1rem !important;
    text-align: left !important;
    color: #d1d5db !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    line-height: 1.4 !important;
    height: 100% !important;
    box-shadow: 0 2px 6px rgba(0,0,0,0.15) !important;
    transition: all 0.2s ease !important;
}

.prompt-card button:hover {
    background-color: #333333 !important;
    border-color: rgba(255, 255, 255, 0.2) !important;
    color: #ffffff !important;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.3) !important;
}

/* Status Badges */
.badge-online {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background-color: rgba(16, 163, 127, 0.15);
    color: #10a37f;
    border: 1px solid rgba(16, 163, 127, 0.3);
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 0.78rem;
    font-weight: 600;
}

.badge-demo {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background-color: rgba(245, 158, 11, 0.15);
    color: #f59e0b;
    border: 1px solid rgba(245, 158, 11, 0.3);
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 0.78rem;
    font-weight: 600;
}

/* Custom Scrollbars */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}
::-webkit-scrollbar-track {
    background: transparent;
}
::-webkit-scrollbar-thumb {
    background: #3a3a3a;
    border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
    background: #555555;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(6px); }
    to { opacity: 1; transform: translateY(0); }
}
</style>
"""
