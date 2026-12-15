import os
import sys
from pathlib import Path

# Mocked tests must never use a real key. Set a fake one before server.py loads
# backend/.env (python-dotenv does not override variables that already exist).
os.environ["OPENAI_API_KEY"] = "test-key-not-real"
# The same for Anthropic. The base URL points at a closed local port, so even a client that
# was built by mistake could not reach the paid API.
os.environ["ANTHROPIC_API_KEY"] = "test-key-not-real"
os.environ["ANTHROPIC_BASE_URL"] = "http://127.0.0.1:9"
os.environ["ANTHROPIC_MODEL"] = "claude-fable-5-2"
os.environ.pop("ANTHROPIC_EFFORT", None)
os.environ.pop("ANTHROPIC_AUTH_TOKEN", None)
os.environ["CONVERSATION_STUDIO_MOCK"] = "0"

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# Shared test data such as prompt_mode_cases.py, also used by the live tests.
sys.path.insert(0, str(Path(__file__).resolve().parent))
