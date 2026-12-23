
import os
from pathlib import Path
from dotenv import load_dotenv


# Load environment variables from the project directory
ENV_FILE = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)


class Config:
    # Application security
    SECRET_KEY = os.getenv("SECRET_KEY")

    # Database configuration
    DB_HOST = os.getenv("DB_HOST")
    DB_PORT = os.getenv("DB_PORT")
    DB_NAME = os.getenv("DB_NAME")
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")


# Ensure the application has a secret key
if not Config.SECRET_KEY:
    raise RuntimeError(
        "SECRET_KEY is missing. Check your environment configuration."
    )
