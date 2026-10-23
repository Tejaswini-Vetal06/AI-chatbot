import os
import json
import time
import requests
from typing import Generator, List, Dict, Any, Optional

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config", "prompts.json")

# Fallback defaults in case JSON is missing
DEFAULT_CONFIG: Dict[str, Any] = {
    "settings": {
        "default_host": "http://localhost:11434",
        "default_model": "llama3.2:latest",
        "default_temperature": 0.7,
        "default_top_p": 0.9,
        "request_timeout_seconds": 120
    },
    "personas": [
        {
            "id": "helpful_assistant",
            "name": "Helpful Assistant",
            "icon": "🤖",
            "description": "General helper with clean formatting",
            "system_prompt": "You are a helpful, accurate AI assistant. Answer clearly and format responses with clean Markdown."
        },
        {
            "id": "software_engineer",
            "name": "Senior Software Engineer",
            "icon": "💻",
            "description": "Production code with error handling and syntax highlighting",
            "system_prompt": "You are an expert software engineer. Provide production-ready, well-commented code with error handling and markdown syntax highlighting."
        },
        {
            "id": "science_explainer",
            "name": "Science Explainer (ELI5)",
            "icon": "🧠",
            "description": "Simple analogies and step-by-step explanations without jargon",
            "system_prompt": "Explain complex technical and scientific concepts simply using intuitive analogies, real-world examples, and step-by-step explanations without jargon."
        },
        {
            "id": "creative_writer",
            "name": "Creative Writer",
            "icon": "✍️",
            "description": "Engaging stories, copy, and prose",
            "system_prompt": "You are a creative writer. Craft engaging, vivid, and well-structured stories, copy, and prose."
        },
        {
            "id": "concise_direct",
            "name": "Concise & Direct",
            "icon": "⚡",
            "description": "Direct, factual answers without conversational filler",
            "system_prompt": "Provide direct, factual answers without conversational filler or pleasantries. Get straight to the point."
        }
    ],
    "starter_cards": [
        {"title": "💡 Explain quantum computing", "prompt": "Explain qubits and superposition in simple terms for a beginner"},
        {"title": "🐍 Python Web Scraper", "prompt": "Write a clean Python script using requests and BeautifulSoup to scrape news headlines"},
        {"title": "🚀 Optimize a SQL Query", "prompt": "How do I optimize slow SQL queries with indexes and execution plans?"},
        {"title": "📝 Professional Email", "prompt": "Draft a polite, professional follow-up email to a client after a proposal"}
    ]
}


def load_config() -> Dict[str, Any]:
    """Loads configuration and prompts from JSON, falling back to defaults on error."""
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and "personas" in data:
                    return data
        except Exception:
            pass
    return DEFAULT_CONFIG


# Cached configuration
_config = load_config()
DEFAULT_OLLAMA_HOST = _config.get("settings", {}).get("default_host", "http://localhost:11434")

# Backward-compatible dictionary for existing UI and tests
def build_persona_presets() -> Dict[str, str]:
    cfg = load_config()
    presets: Dict[str, str] = {}
    for p in cfg.get("personas", []):
        display_label = f"{p.get('icon', '')} {p.get('name', '')}".strip()
        presets[display_label] = p.get("system_prompt", "")
    presets["🛠️ Custom System Prompt"] = ""
    return presets


PERSONA_PRESETS = build_persona_presets()


class OllamaClient:
    def __init__(self, host: str = DEFAULT_OLLAMA_HOST):
        self.host = host.rstrip("/")

    def check_connection(self) -> Dict[str, Any]:
        """Check if Ollama server is reachable and fetch available models."""
        try:
            resp = requests.get(f"{self.host}/api/tags", timeout=2.0)
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    models = [m.get("name") for m in data.get("models", []) if m.get("name")]
                    return {
                        "online": True,
                        "models": models,
                        "message": f"Connected to Ollama ({len(models)} model(s) found)"
                    }
                except json.JSONDecodeError:
                    return {
                        "online": False,
                        "models": [],
                        "message": "Ollama responded with invalid JSON format."
                    }
            return {
                "online": False,
                "models": [],
                "message": f"Ollama returned HTTP status {resp.status_code}"
            }
        except requests.exceptions.ConnectionError:
            return {
                "online": False,
                "models": [],
                "message": f"Could not connect to Ollama at {self.host}. Is Ollama running?"
            }
        except Exception as e:
            return {
                "online": False,
                "models": [],
                "message": f"Connection check failed: {str(e)}"
            }

    def pull_model(self, model_name: str) -> Generator[Dict[str, Any], None, None]:
        """Pulls a model from Ollama and streams progress updates."""
        try:
            with requests.post(
                f"{self.host}/api/pull",
                json={"name": model_name.strip(), "stream": True},
                stream=True,
                timeout=600
            ) as resp:
                if resp.status_code != 200:
                    yield {"status": f"Error (HTTP {resp.status_code}): {resp.text}", "error": True, "done": True}
                    return
                for line in resp.iter_lines(decode_unicode=True):
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                        if "error" in data:
                            yield {"status": f"Error: {data['error']}", "error": True, "done": True}
                            return
                        yield data
                        if data.get("status") == "success":
                            yield {"status": "success", "error": False, "done": True}
                            break
                    except json.JSONDecodeError:
                        continue
        except requests.exceptions.Timeout:
            yield {"status": "Download timed out. Try again or pull smaller model.", "error": True, "done": True}
        except Exception as e:
            yield {"status": f"Download failed: {str(e)}", "error": True, "done": True}

    def stream_chat(
        self,
        messages: List[Dict[str, str]],
        model: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> Generator[str, None, None]:
        """Streams response tokens from Ollama or fallback simulator."""
        
        # If in demo simulator mode or ollama offline
        if "demo" in model.lower() or not model:
            yield from self._stream_demo_response(messages, system_prompt)
            return

        payload_messages = []
        if system_prompt and system_prompt.strip():
            payload_messages.append({"role": "system", "content": system_prompt.strip()})

        for m in messages:
            payload_messages.append({
                "role": m.get("role", "user"),
                "content": m.get("content", "")
            })

        payload = {
            "model": model,
            "messages": payload_messages,
            "stream": True,
            "options": {
                "temperature": temperature,
                "top_p": top_p
            }
        }

        try:
            with requests.post(
                f"{self.host}/api/chat",
                json=payload,
                stream=True,
                timeout=120
            ) as response:
                if response.status_code != 200:
                    yield f"⚠️ **Ollama Error (HTTP {response.status_code}):** {response.text}\n\nMake sure model `{model}` is installed via `ollama run {model}`."
                    return

                for line in response.iter_lines(decode_unicode=True):
                    if not line:
                        continue
                    try:
                        chunk = json.loads(line)
                        content = chunk.get("message", {}).get("content", "")
                        if content:
                            yield content
                        if chunk.get("done", False):
                            break
                    except json.JSONDecodeError:
                        continue

        except requests.exceptions.ConnectionError:
            yield f"⚠️ **Connection Lost:** Ollama server at `{self.host}` is not reachable.\n\n"
            yield "To use local models, ensure Ollama is running (`ollama serve` or open Ollama app) or switch to Demo Mode in the sidebar."
        except Exception as e:
            yield f"⚠️ **Error communicating with model:** {str(e)}"

    def _stream_demo_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> Generator[str, None, None]:
        """Provides an intelligent streaming simulation response when Ollama is offline or in demo mode."""
        last_user_msg = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last_user_msg = m.get("content", "").strip()
                break

        query = last_user_msg.lower()

        # Generate contextual sample responses
        if any(w in query for w in ["hi", "hello", "hey", "who are you", "what are you"]):
            response_text = (
                "Hello! I am your **local AI chatbot** running on your computer.\n\n"
                "Here are some things I can help you with:\n"
                "- 💻 **Writing & Debugging Code** in Python, JavaScript, SQL, C++, etc.\n"
                "- 🧠 **Explaining Concepts** with simple analogies\n"
                "- ✍️ **Drafting Articles, Emails, and Creative Writing**\n"
                "- 📊 **Data Analysis & Architecture Review**\n\n"
                "> 💡 **Local Offline LLMs:** You are currently in **Demo Simulator Mode**. "
                "To connect a real local AI model (like Llama 3.2, DeepSeek-R1, or Mistral), simply run "
                "`ollama run llama3.2` and select it from the sidebar!"
            )
        elif any(w in query for w in ["code", "python", "script", "function", "program", "sql", "bug", "javascript"]):
            response_text = (
                "Here is a clean Python example demonstrating clean architecture and error handling:\n\n"
                "```python\n"
                "import time\n"
                "from typing import List, Dict, Any\n\n"
                "class TaskProcessor:\n"
                "    \"\"\"Processes batches of data with retry logic.\"\"\"\n"
                "    def __init__(self, batch_size: int = 100):\n"
                "        self.batch_size = batch_size\n"
                "        self.processed_count = 0\n\n"
                "    def process_items(self, items: List[Dict[str, Any]]) -> Dict[str, Any]:\n"
                "        results = []\n"
                "        for i in range(0, len(items), self.batch_size):\n"
                "            chunk = items[i:i + self.batch_size]\n"
                "            for item in chunk:\n"
                "                results.append({\n"
                "                    \"id\": item.get(\"id\"),\n"
                "                    \"status\": \"completed\",\n"
                "                    \"processed_at\": time.time()\n"
                "                })\n"
                "                self.processed_count += 1\n"
                "        return {\"total\": self.processed_count, \"items\": results}\n\n"
                "# Example execution\n"
                "if __name__ == '__main__':\n"
                "    processor = TaskProcessor(batch_size=50)\n"
                "    sample_data = [{'id': i, 'name': f'task_{i}'} for i in range(1, 10)]\n"
                "    summary = processor.process_items(sample_data)\n"
                "    print(f'Processed {summary[\"total\"]} items successfully!')\n"
                "```\n\n"
                "### Key Highlights:\n"
                "1. **Type hints** for robust static type checking.\n"
                "2. **Chunking mechanism** prevents memory spikes on large datasets.\n"
                "3. **Extensible structure** easy to plug into async queues or worker threads."
            )
        elif any(w in query for w in ["explain", "quantum", "how does", "what is"]):
            response_text = (
                "### Understanding the Concept Simply (ELI5)\n\n"
                "Imagine you have a normal coin lying flat on a table. It can only ever show **Heads** or **Tails**. "
                "This is how traditional computers store data: as bits that are either **0** or **1**.\n\n"
                "Now, imagine you flick the coin so it **spins rapidly on the table**. While it's spinning:\n"
                "- It isn't just heads.\n"
                "- It isn't just tails.\n"
                "- It has a probability of being either one until you slam your hand down to stop it!\n\n"
                "In quantum computing, this spinning coin is a **qubit** in **Superposition**. "
                "Because millions of qubits can explore possibilities simultaneously, quantum computers can solve "
                "certain cryptographic and molecular simulation problems exponentially faster than classical supercomputers."
            )
        else:
            response_text = (
                f"You asked: *\"{last_user_msg}\"*\n\n"
                "Here is a direct response:\n\n"
                "1. **Analysis & Core Principles:** Identify the objective, constraints, and edge cases.\n"
                "2. **Step-by-step Execution:**\n"
                "   - Optimize for clarity and simplicity.\n"
                "   - Keep implementations modular and easy to test.\n"
                "   - Verify with sample inputs.\n\n"
                "> 💡 *Tip: Connect Ollama locally (`ollama run llama3.2`) for full unlimited offline neural network reasoning!*"
            )

        # Stream words with natural typing cadence
        words = response_text.split(" ")
        for i, word in enumerate(words):
            yield word + (" " if i < len(words) - 1 else "")
            time.sleep(0.015)
