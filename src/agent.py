import time
import base64
import json
import io
import logging
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import mss
import ollama

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except Exception as e:
    PYAUTOGUI_AVAILABLE = False
    print(f"Warning: pyautogui not available ({e}). Agent will run in observation mode.")

from src.config import MODEL_NAME, KEY_MAPPING, LOGS_DIR, TICK_RATE, WINDOW_NAME

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("PokemonAgent")

class PokemonAgent:
    def __init__(self, session_id=None):
        self.session_id = session_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_dir = LOGS_DIR / self.session_id
        self.images_dir = self.session_dir / "images"
        self.log_file = self.session_dir / "log.jsonl"

        self.session_dir.mkdir(parents=True, exist_ok=True)
        self.images_dir.mkdir(exist_ok=True)

        self.sct = mss.mss()
        self.monitor = self.sct.monitors[1] # Default to primary monitor
        # TODO: Implement window finding to narrow down self.monitor to the mGBA window

        logger.info(f"Agent initialized. Session: {self.session_id}")

    def capture_screen(self):
        # Capture full screen for now.
        # Future: Crop to mGBA window.
        screenshot = self.sct.grab(self.monitor)
        img = np.array(screenshot)
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        return img

    def encode_image(self, image):
        _, buffer = cv2.imencode('.jpg', image)
        return base64.b64encode(buffer).decode('utf-8')

    def save_state(self, image, step_data):
        # Save exact image seen by AI
        filename = f"frame_{int(time.time()*1000)}.jpg"
        cv2.imwrite(str(self.images_dir / filename), image)

        # Log entry
        entry = {
            "timestamp": time.time(),
            "image_file": filename,
            **step_data
        }

        with open(self.log_file, "a") as f:
            f.write(json.dumps(entry) + "\n")

    def think(self, image_b64):
        prompt = (
            "You are playing Pokemon FireRed. "
            "Analyze the current game state from the screen. "
            "Decide the single best button to press next. "
            "Available keys: UP, DOWN, LEFT, RIGHT, A, B, START, SELECT, L, R. "
            "Output strictly JSON: {\"thought\": \"reasoning...\", \"action\": \"KEY\"}."
        )

        try:
            response = ollama.generate(
                model=MODEL_NAME,
                prompt=prompt,
                images=[image_b64],
                format="json",
                stream=False
            )
            return json.loads(response['response'])
        except Exception as e:
            logger.error(f"Thinking failed: {e}")
            return {"thought": "Error thinking", "action": "WAIT"}

    def act(self, action_key):
        action_key = action_key.upper()
        if action_key not in KEY_MAPPING:
            logger.warning(f"Unknown action: {action_key}")
            return

        py_key = KEY_MAPPING[action_key]
        logger.info(f"Action: {action_key} -> Key: {py_key}")

        if PYAUTOGUI_AVAILABLE:
            pyautogui.press(py_key)
        else:
            logger.info("(Dry Run) Key press simulated.")

    def run(self):
        logger.info("Starting Game Loop...")
        try:
            while True:
                start_time = time.time()

                # 1. Perceive
                frame = self.capture_screen()
                frame_b64 = self.encode_image(frame)

                # 2. Think
                decision = self.think(frame_b64)
                logger.info(f"Thought: {decision.get('thought')}")

                # 3. Act
                self.act(decision.get('action', 'WAIT'))

                # 4. Log
                self.save_state(frame, decision)

                # Wait for tick
                elapsed = time.time() - start_time
                sleep_time = max(0, TICK_RATE - elapsed)
                time.sleep(sleep_time)

        except KeyboardInterrupt:
            logger.info("Agent stopped by user.")

if __name__ == "__main__":
    agent = PokemonAgent()
    agent.run()
