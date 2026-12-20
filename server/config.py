import os
from pathlib import Path

from dotenv import load_dotenv


ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ENV_FILE)

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
if not JWT_SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY is required. Set it in the root .env file or environment."
    )

COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"

INITIAL_ADMIN_USERNAME = os.getenv("INITIAL_ADMIN_USERNAME")
INITIAL_ADMIN_PASSWORD = os.getenv("INITIAL_ADMIN_PASSWORD")
INITIAL_ADMIN_NAME = os.getenv("INITIAL_ADMIN_NAME", "Initial Administrator")
INITIAL_ADMIN_PHONE = os.getenv("INITIAL_ADMIN_PHONE", "")
