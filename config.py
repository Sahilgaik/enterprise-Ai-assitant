"""
Configuration for the Enterprise AI Assistant.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from current dir or parent dir
load_dotenv()
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# ── AWS Credentials ──────────────────────────────────────────────────────────
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "")

# ── AWS Bedrock ──────────────────────────────────────────────────────────────
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "qwen.qwen3-next-80b-a3b")

# ── Agent Settings ───────────────────────────────────────────────────────────
MAX_TOOL_ITERATIONS = int(os.getenv("MAX_TOOL_ITERATIONS", "5"))
MAX_CONVERSATION_HISTORY = int(os.getenv("MAX_CONVERSATION_HISTORY", "20"))
MODEL_TEMPERATURE = float(os.getenv("MODEL_TEMPERATURE", "0.3"))
MODEL_MAX_TOKENS = int(os.getenv("MODEL_MAX_TOKENS", "2048"))
