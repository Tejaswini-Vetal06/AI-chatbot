import os
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
CONVERSATIONS_FILE = os.path.join(DATA_DIR, "conversations.json")


def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(CONVERSATIONS_FILE):
        with open(CONVERSATIONS_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=2)


class ChatManager:
    """Manages chat sessions, messages, and persistence."""

    def __init__(self):
        ensure_data_dir()

    def _load_all(self) -> Dict[str, Any]:
        ensure_data_dir()
        if not os.path.exists(CONVERSATIONS_FILE):
            return {}
        try:
            with open(CONVERSATIONS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            # Protect user data by creating a backup before resetting
            try:
                import shutil
                shutil.copyfile(CONVERSATIONS_FILE, CONVERSATIONS_FILE + ".bak")
            except Exception:
                pass
            return {}

    def _save_all(self, data: Dict[str, Any]):
        ensure_data_dir()
        with open(CONVERSATIONS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def list_sessions(self) -> List[Dict[str, Any]]:
        """Returns a list of sessions sorted by last updated timestamp descending."""
        data = self._load_all()
        sessions = []
        for session_id, s in data.items():
            sessions.append({
                "id": session_id,
                "title": s.get("title", "New Chat"),
                "created_at": s.get("created_at", ""),
                "updated_at": s.get("updated_at", ""),
                "message_count": len(s.get("messages", []))
            })
        sessions.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
        return sessions

    def create_session(self, title: str = "New Chat") -> str:
        data = self._load_all()
        session_id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        data[session_id] = {
            "id": session_id,
            "title": title,
            "created_at": now,
            "updated_at": now,
            "messages": []
        }
        self._save_all(data)
        return session_id

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        data = self._load_all()
        return data.get(session_id)

    def update_session_title(self, session_id: str, new_title: str):
        data = self._load_all()
        if session_id in data:
            data[session_id]["title"] = new_title[:40].strip() or "Untitled Chat"
            data[session_id]["updated_at"] = datetime.now().isoformat()
            self._save_all(data)

    def delete_session(self, session_id: str):
        data = self._load_all()
        if session_id in data:
            del data[session_id]
            self._save_all(data)

    def clear_all_sessions(self):
        self._save_all({})

    def get_messages(self, session_id: str) -> List[Dict[str, Any]]:
        session = self.get_session(session_id)
        if session:
            return session.get("messages", [])
        return []

    def add_message(self, session_id: str, role: str, content: str) -> Dict[str, Any]:
        data = self._load_all()
        if session_id not in data:
            self.create_session()
            data = self._load_all()

        message = {
            "id": str(uuid.uuid4()),
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        data[session_id]["messages"].append(message)
        data[session_id]["updated_at"] = datetime.now().isoformat()

        # Automatically derive a title from the first user message if still default
        if len(data[session_id]["messages"]) == 1 and role == "user":
            snippet = content.strip().split("\n")[0][:32]
            if snippet:
                data[session_id]["title"] = snippet + ("..." if len(content) > 32 else "")

        self._save_all(data)
        return message

    def export_as_markdown(self, session_id: str) -> str:
        session = self.get_session(session_id)
        if not session:
            return ""
        lines = [
            f"# {session.get('title', 'Chat Export')}",
            f"*Exported on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
            "",
            "---",
            ""
        ]
        for msg in session.get("messages", []):
            role_label = "**User**" if msg["role"] == "user" else "**ChatGPT**"
            lines.append(f"{role_label}:")
            lines.append(f"{msg['content']}")
            lines.append("")
            lines.append("---")
            lines.append("")
        return "\n".join(lines)

