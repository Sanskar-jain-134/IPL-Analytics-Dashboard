import os
from pathlib import Path
import tomllib

from groq import Groq


def _get_api_key():
    api_key = os.environ.get("GROQ_API_KEY")
    if api_key:
        return api_key

    secrets_path = Path(__file__).parent / ".streamlit" / "secrets.toml"
    if secrets_path.exists():
        with secrets_path.open("rb") as secrets_file:
            return tomllib.load(secrets_file).get("GROQ_API_KEY", "")
    return ""


api_key = _get_api_key()
if not api_key:
    raise SystemExit("GROQ_API_KEY is not set in the environment or .streamlit/secrets.toml")

client = Groq(api_key=api_key)

try:
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": "Hello"}],
    )
    print(response.choices[0].message.content)
except Exception as exc:
    print(type(exc).__name__, exc)
    if getattr(exc, "response", None) is not None:
        print("Details:", exc.response.text)
