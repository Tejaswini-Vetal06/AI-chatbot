CHATGPT_CUSTOM_CSS = """
<style>
/* Import Inter Font */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

/* App Background */
.stApp {
    background-color: #212121;
    color: #ececec;
}

/* Top Header Bar */
header[data-testid="stHeader"] {
    background: transparent;
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background-color: #171717 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
}

section[data-testid="stSidebar"] .stButton button {
    border-radius: 8px;
    font-weight: 500;
    transition: all 0.2s ease;
}

/* Primary "+ New Chat" Button */
div[data-testid="stSidebar"] div.row-widget.stButton:first-child button {
    background-color: #2f2f2f !important;
    color: #ececec !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    padding: 0.6rem 1rem !important;
    font-weight: 600 !important;
    width: 100% !important;
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 8px;
}
div[data-testid="stSidebar"] div.row-widget.stButton:first-child button:hover {
    background-color: #3b3b3b !important;
    border-color: rgba(255, 255, 255, 0.3) !important;
    transform: translateY(-1px);
}

/* History session list buttons */
.session-active button {
    background-color: #212121 !important;
    color: #ffffff !important;
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
}

.session-inactive button {
    background-color: transparent !important;
    color: #b4b4b4 !important;
    border: none !important;
    text-align: left !important;
}
.session-inactive button:hover {
    background-color: #212121 !important;
    color: #ffffff !important;
}

/* Chat Message Containers */
div[data-testid="stChatMessage"] {
    padding: 1.25rem 1.5rem !important;
    border-radius: 14px !important;
    margin-bottom: 0.75rem !important;
    transition: background 0.15s ease;
}

/* User Message: Sleek pill bubble */
div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) {
    background-color: #2f2f2f !important;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 18px 18px 4px 18px !important;
    max-width: 85%;
    margin-left: auto !important;
}

/* Assistant Message: Clean background with left accent */
div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-assistant"]) {
    background-color: transparent !important;
    border-left: 2px solid #10a37f !important;
    border-radius: 4px 18px 18px 18px !important;
}

/* Chat Input Bar */
div[data-testid="stChatInput"] {
    background-color: transparent !important;
    padding-bottom: 1.5rem !important;
}

div[data-testid="stChatInput"] > div {
    background-color: #2f2f2f !important;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    border-radius: 24px !important;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25) !important;
    transition: border 0.2s ease, box-shadow 0.2s ease;
}

div[data-testid="stChatInput"] > div:focus-within {
    border-color: #10a37f !important;
    box-shadow: 0 0 0 2px rgba(16, 163, 127, 0.3) !important;
}

div[data-testid="stChatInput"] textarea {
    color: #ececec !important;
    font-size: 1rem !important;
}

/* Code block enhancements */
pre {
    background-color: #171717 !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 8px !important;
    padding: 1rem !important;
}

code {
    color: #58a6ff !important;
    font-family: 'Consolas', 'Fira Code', monospace !important;
}

/* ChatGPT Welcome Hero */
.chatgpt-hero {
    text-align: center;
    padding: 3rem 1rem 2rem 1rem;
    animation: fadeIn 0.4s ease-in-out;
}

.chatgpt-logo-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 64px;
    height: 64px;
    border-radius: 50%;
    background: linear-gradient(135deg, #10a37f 0%, #1a7f64 100%);
    box-shadow: 0 8px 24px rgba(16, 163, 127, 0.35);
    margin-bottom: 1rem;
}

.chatgpt-hero h1 {
    font-size: 2rem;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 0.5rem;
}

.chatgpt-hero p {
    color: #9e9e9e;
    font-size: 1rem;
    max-width: 520px;
    margin: 0 auto;
}

/* Suggestion Cards Grid */
.suggestion-card {
    background-color: #2f2f2f;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    cursor: pointer;
    transition: all 0.2s ease;
    text-align: left;
    height: 100%;
}

.suggestion-card:hover {
    background-color: #383838;
    border-color: rgba(255, 255, 255, 0.2);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.suggestion-title {
    font-weight: 600;
    color: #ececec;
    font-size: 0.95rem;
    margin-bottom: 0.25rem;
    display: flex;
    align-items: center;
    gap: 6px;
}

.suggestion-desc {
    color: #9e9e9e;
    font-size: 0.82rem;
    line-height: 1.35;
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
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}
</style>
"""
