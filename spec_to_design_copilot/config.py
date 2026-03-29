import os
import load_dotenv

load_dotenv.load_dotenv()

PAGE_TITLE = "⚡ Spec-to-Design Copilot"
PAGE_ICON = "⚡"
PAGE_LAYOUT = "wide"


def get_env(name: str, required: bool = True) -> str:
    value = os.getenv(name)
    if required and not value:
        raise ValueError(f"{name} is not set.")
    return value or ""
