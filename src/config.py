# src/config.py
import os
from dotenv import load_dotenv
load_dotenv()

USE_DEEPSEEK = os.getenv("USE_DEEPSEEK", "false").lower() == "true"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DEESEEK_API_KEY = os.getenv("DEESEEK_API_KEY")
DEESEEK_BASE_URL = os.getenv("DEESEEK_BASE_URL", "https://api.deepseek.com/v1")
