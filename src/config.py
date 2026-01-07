import os
from pathlib import Path

# AI Configuration
MODEL_NAME = "llava"  # Make sure to 'ollama pull llava' first
OLLAMA_API_URL = "http://localhost:11434/api/generate"
TICK_RATE = 2.0  # Seconds between frames

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
LOGS_DIR = PROJECT_ROOT / "logs"

# Window Configuration
WINDOW_NAME = "mGBA"  # Title to search for

# Key Mapping (AI Action -> Keyboard Key)
# Default mGBA keys: Z=A, X=B, A=L, S=R, Enter=Start, Backspace=Select
KEY_MAPPING = {
    "UP": "up",
    "DOWN": "down",
    "LEFT": "left",
    "RIGHT": "right",
    "A": "z",
    "B": "x",
    "START": "enter",
    "SELECT": "backspace",
    "L": "a",
    "R": "s"
}

# Ensure logs exist
os.makedirs(LOGS_DIR, exist_ok=True)
