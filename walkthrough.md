# Project Handover: AI Plays Pokemon (Migration to macOS)

We have successfully scaffolded the project and implemented the core logic. The current environment (Headless Linux) prevented full runtime verification of screen capture and input simulation, but the code logic is sound.

## Current Status
- **Project Structure**: Initialized with `uv` and `pyproject.toml`.
- **Core Logic**:
    - `src/agent.py`: Main loop (Perceive -> Think -> Act) is implemented.
    - `src/config.py`: Configuration for Model, Keys, and Logging.
    - `tools/check_env.py`: Environment verification script (Note: currently checks for Linux-specific tools like `xdotool`).
    - `tools/video_generator.py`: Script to stitch logs into a video.
- **Dependencies**: `ollama`, `opencv-python`, `pyautogui`, `mss`, `numpy`.

## macOS Setup Instructions

1.  **Install System Dependencies**:
    - Install **Ollama**: Download from [ollama.com](https://ollama.com) or `brew install ollama`.
    - Pull the model: `ollama pull llava`.
    - Start the server: `ollama serve`.

2.  **Project Setup**:
    - Install `uv` if not present: `curl -LsSf https://astral.sh/uv/install.sh | sh`.
    - Sync dependencies:
      ```bash
      uv sync
      ```

3.  **Permissions (Critical)**:
    - **Screen Recording**: macOS requires you to explicitly grant "Screen Recording" permission to your terminal (i.e., iTerm2, Terminal) or IDE (VS Code) for `mss` to see the screen.
    - **Accessibility**: Grant "Accessibility" permission to allow `pyautogui` to control the keyboard.

4.  **Code Adjustments**:
    - **`tools/check_env.py`**: The check for `xdotool` is Linux-specific. You can ignore it or remove `check_tools()` on macOS.
    - **Window Finding**: On macOS, `pygetwindow` (used by `pyautogui`) might behave differently. You may need to use `Quartz` or simpler AppleScript solutions if you need to find the specific "mGBA" window coordinates. For now, the agent captures the *entire* primary monitor.

## Next Steps
1.  Run `uv run main.py`.
2.  Open mGBA and load Pokemon FireRed.
3.  Ensure the mGBA window is on the primary monitor.
4.  Verify the agent is "thinking" (logs appear in `logs/`).
5.  If the agent sees black screens, check System Settings -> Privacy & Security -> Screen Recording.
