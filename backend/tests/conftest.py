import os
import sys
from pathlib import Path

# Mocked tests must never use a real key. Set a fake one before server.py loads
# backend/.env (python-dotenv does not override variables that already exist).
os.environ["OPENAI_API_KEY"] = "test-key-not-real"
# Every OpenAI client (Writing, Conversation, transcription, cleanup) reads this base URL. It points
# at a closed local port, so even a client that was built by mistake could not reach the paid API.
os.environ["OPENAI_BASE_URL"] = "http://127.0.0.1:9"
os.environ["OPENAI_CONVERSATION_MODEL"] = "gpt-6.1-terra"
os.environ["OPENAI_CONVERSATION_REASONING_EFFORT"] = ""
os.environ["OPENAI_DICTATION_CLEANUP_MODEL"] = "gpt-6-luna"
os.environ["CONVERSATION_STUDIO_MOCK"] = "0"
# Pre-migration settings: set empty so a developer's backend/.env cannot fill them in.
for _name in ("ANTHROPIC_API_KEY", "ANTHROPIC_MODEL", "ANTHROPIC_EFFORT", "ANTHROPIC_BASE_URL",
              "ANTHROPIC_AUTH_TOKEN", "DICTATION_CLEANUP_MODEL"):
    os.environ[_name] = ""
# Smart Dictation: off unless a test switches it on.
os.environ["DICTATION_ENABLED"] = "0"
os.environ["DICTATION_MOCK"] = "0"
os.environ["DICTATION_CLEANUP_ENABLED"] = "0"
os.environ["DICTATION_ALLOW_REMOTE"] = "0"
os.environ["OPENAI_TRANSCRIPTION_MODEL"] = "gpt-transcribe"
# Set (not removed), because server.py's load_dotenv fills in any variable that is missing, so a
# value in a developer's backend/.env could otherwise leak into the tests.
os.environ["DICTATION_MAX_TRANSCRIPTIONS"] = ""
os.environ["DICTATION_MAX_CLEANUPS"] = ""
os.environ["VERCEL"] = ""

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# Shared test data such as prompt_mode_cases.py, also used by the live tests.
sys.path.insert(0, str(Path(__file__).resolve().parent))
