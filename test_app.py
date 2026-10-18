import os
import shutil
import unittest
from chat_manager import ChatManager
from llm_client import OllamaClient, PERSONA_PRESETS


class TestChatGPTClone(unittest.TestCase):
    def setUp(self):
        self.cm = ChatManager()
        # Clean test state
        self.cm.clear_all_sessions()

    def test_session_lifecycle(self):
        # 1. Create session
        sid = self.cm.create_session("Test Chat")
        self.assertIsNotNone(sid)
        
        session = self.cm.get_session(sid)
        self.assertEqual(session["title"], "Test Chat")
        self.assertEqual(len(session["messages"]), 0)

        # 2. Add User Message
        user_msg = self.cm.add_message(sid, "user", "Hello, who are you?")
        self.assertEqual(user_msg["role"], "user")
        self.assertEqual(user_msg["content"], "Hello, who are you?")

        # Title auto-derivation test
        updated_session = self.cm.get_session(sid)
        self.assertIn("Hello, who are you", updated_session["title"])

        # 3. Add Assistant Message
        asst_msg = self.cm.add_message(sid, "assistant", "I am ChatGPT.")
        self.assertEqual(asst_msg["role"], "assistant")

        msgs = self.cm.get_messages(sid)
        self.assertEqual(len(msgs), 2)

        # 4. Export Markdown
        md = self.cm.export_as_markdown(sid)
        self.assertIn("# Hello", md)
        self.assertIn("**User**:", md)
        self.assertIn("**ChatGPT**:", md)

        # 5. Rename Session
        self.cm.update_session_title(sid, "Custom Renamed Title")
        self.assertEqual(self.cm.get_session(sid)["title"], "Custom Renamed Title")

        # 6. Delete Session
        self.cm.delete_session(sid)
        self.assertIsNone(self.cm.get_session(sid))

    def test_llm_demo_stream(self):
        client = OllamaClient()
        test_messages = [{"role": "user", "content": "Explain quantum computing"}]
        tokens = list(client.stream_chat(test_messages, model="🎭 Demo Mode"))
        full_text = "".join(tokens)
        self.assertTrue(len(full_text) > 50)
        self.assertIn("quantum", full_text.lower())

    def test_personas_exist(self):
        self.assertIn("🤖 Helpful Assistant (Default ChatGPT)", PERSONA_PRESETS)
        self.assertIn("💻 Senior Software Engineer", PERSONA_PRESETS)
        self.assertTrue(len(PERSONA_PRESETS) >= 5)


if __name__ == "__main__":
    unittest.main()

