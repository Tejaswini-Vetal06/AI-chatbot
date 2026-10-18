import json
import time
import requests
from typing import Generator, List, Dict, Any, Optional

DEFAULT_OLLAMA_HOST = "http://localhost:11434"

PERSONA_PRESETS = {
    "🤖 Helpful Assistant (Default ChatGPT)": (
        "You are ChatGPT, a large language model trained by OpenAI. "
        "Carefully follow the user's instructions. Respond using clear, well-formatted Markdown. "
        "Be friendly, concise, intelligent, and helpful."
    ),
    "💻 Senior Software Engineer": (
        "You are an expert Senior Staff Software Engineer and architect. "
        "Provide production-ready, clean, well-commented code with robust error handling, "
        "clean architecture, and explain trade-offs clearly. Always use proper markdown syntax highlighting."
    ),
    "🧠 Science & Tech Explainer (ELI5)": (
        "You are an exceptional science communicator like Richard Feynman or Carl Sagan. "
        "Explain complex technical, mathematical, or scientific concepts using intuitive analogies, "
        "clear real-world examples, and step-by-step clarity without overwhelming jargon."
    ),
    "✍️ Creative Writer & Copywriter": (
        "You are an award-winning creative writer, copywriter, and editor. "
        "Write engaging, punchy, vivid, and memorable copy, stories, and prose with exceptional rhythm and style."
    ),
    "⚡ Concise & Direct": (
        "You are a hyper-concise AI assistant. Provide direct, actionable answers with zero fluff, "
        "no unnecessary filler or conversational preamble. Get straight to the point."
    ),
    "🛠️ Custom System Prompt": ""
}


class OllamaClient:
    def __init__(self, host: str = DEFAULT_OLLAMA_HOST):
        self.host = host.rstrip("/")

    def check_connection(self) -> Dict[str, Any]:
        """Check if Ollama server is reachable and fetch available models."""
        try:
            resp = requests.get(f"{self.host}/api/tags", timeout=2.0)
            if resp.status_code == 200:
                data = resp.json()
                models = [m.get("name") for m in data.get("models", []) if m.get("name")]
                return {
                    "online": True,
                    "models": models,
                    "message": f"Connected to Ollama ({len(models)} model(s) found)"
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
                    yield {"status": f"Error (HTTP {resp.status_code}): {resp.text}", "done": True}
                    return
                for line in resp.iter_lines(decode_unicode=True):
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                        yield data
                        if data.get("status") == "success":
                            break
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            yield {"status": f"Download failed: {str(e)}", "done": True}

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
                "Hello! I am your **ChatGPT clone** running locally on your machine.\n\n"
                "Here are some things I can help you with:\n"
                "- 💻 **Writing & Debugging Code** in Python, JavaScript, C++, Rust, etc.\n"
                "- 🧠 **Explaining Concepts** from machine learning to quantum physics\n"
                "- ✍️ **Drafting Articles, Emails, and Creative Writing**\n"
                "- 📊 **Data Analysis & Architecture Design**\n\n"
                "> 💡 **Local Offline LLMs:** You are currently in **Demo Simulator Mode**. "
                "To connect a real local AI model (like Llama 3.2, DeepSeek-R1, or Mistral), simply run "
                "`ollama run llama3.2` and hit **Refresh Models** in the sidebar!"
            )
        elif any(w in query for w in ["code", "python", "script", "function", "program", "sql", "bug", "javascript"]):
            response_text = (
                "Here is a clean, production-ready Python example demonstrating clean architecture and error handling:\n\n"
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
                "            # Simulate work\n"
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
                "Here is an in-depth response:\n\n"
                "1. **Analysis & Core Principles:** When addressing this request, we consider both practical application "
                "and foundational theory.\n"
                "2. **Step-by-step Execution:**\n"
                "   - Identify constraints and desired outcome.\n"
                "   - Optimize for simplicity, efficiency, and clarity.\n"
                "   - Validate against test cases or edge scenarios.\n\n"
                "3. **Recommendation:** You can tailor this further by selecting a specific persona from the sidebar "
                "(e.g., *Senior Software Engineer* or *Concise & Direct*).\n\n"
                "> 💡 *Tip: Once you start Ollama locally (`ollama run llama3.2`), you get full unlimited offline neural network reasoning right here!*"
            )

        # Stream words with natural typing cadence
        words = response_text.split(" ")
        for i, word in enumerate(words):
            yield word + (" " if i < len(words) - 1 else "")
            time.sleep(0.015)
