# Implementation Plan - AI Plays Pokémon

This plan outlines the architecture for an AI agent that plays Pokémon FireRed using a local VLM (Visual Language Model) to perceive the game and a Python script to control the mGBA emulator.

## User Review Required

> [!IMPORTANT]
> **Performance Warning**: Using a Vision Language Model (VLM) like LLaVA for *every frame* is computationally expensive and high latency (1-5 seconds per decision on consumer hardware).
> **Recommendation**: We will implement a "tick rate" system where the AI takes a snapshot every few seconds, rather than real-time 60fps processing.

> [!NOTE]
> **Model Choice**: I strongly recommend using **Ollama** to host the model locally. It abstracts away the complexity of CUDA/PyTorch setup.

## 1. Hosting the Local Model (User Action Required)
To satisfy the requirement of hosting a local model, follow these steps:

1.  **Install Ollama**:
    - Linux: `curl -fsSL https://ollama.com/install.sh | sh`
2.  **Pull a Vision Model**:
    - We need a model that can "see". `llava` is a good starting point.
    - Run: `ollama pull llava` (or `llava:13b` for better reasoning if you have the VRAM).
    - Run: `ollama serve` (this starts the API on localhost:11434).

## 2. Architecture Overview

### Perception (The Eyes)
- **Library**: `mss` (fast screen capture) or `opencv`.
- **Mechanism**:
    1.  Find the "mGBA" window.
    2.  Capture the specific region of the game screen.
    3.  Encode the image to base64.
- **AI Processing**:
    - Send the image + prompt to Ollama (`/api/generate`).
    - Prompt: "You are playing Pokemon. Describe the current state and decide the next move. Output JSON: {thought, action}."

### Control (The Hands)
- **Library**: `pyautogui`.
- **Mapping**:
    - AI Output "UP" -> `pyautogui.press('up')`
    - AI Output "A" -> `pyautogui.press('x')` (default mGBA map)

### Logging & "Consciousness" Stream
- **Structure**:
    - `logs/<session_id>/metadata.json`
    - `logs/<session_id>/images/frame_001.jpg`
    - `logs/<session_id>/log.jsonl` (streaming log)
- **Video Generation**:
    - A post-processing script (`create_video.py`) that reads the JSONL and images.
    - Uses `ffmpeg` to create a side-by-side video: Game Layout | AI Thought Log.

## 3. Proposed Changes (File Structure)

#### [NEW] [pyproject.toml](file:///home/krazyito/git_repos/AI_plays/pyproject.toml)
- Build system: `hatchling` or `setuptools`.
- Dependencies:
    - `ollama`
    - `opencv-python`
    - `pyautogui`
    - `mss`
    - `numpy`

#### [NEW] [config.py](file:///home/krazyito/git_repos/AI_plays/src/config.py)
- Configuration for Model Name ("llava"), Tick Rate, Key Mappings.

#### [NEW] [agent.py](file:///home/krazyito/git_repos/AI_plays/src/agent.py)
- Main Class `PokemonAgent`.
- Methods: `capture_state()`, `think(image)`, `act(action)`.

#### [NEW] [main.py](file:///home/krazyito/git_repos/AI_plays/main.py)
- Entry point. Initializes the loop.

#### [NEW] [video_generator.py](file:///home/krazyito/git_repos/AI_plays/tools/video_generator.py)
- The tool to convert logs to video.

## 4. Verification Plan

### Automated Tests
- We cannot easily unit test the "Game" interaction without a mock, but we can test:
    - **Ollama Connection**: A script to ping the local API.
    - **Screen Capture**: A script to take one screenshot and save it (manual check).

### Manual Verification
1.  **Environment Check**: Run `python tools/check_env.py` to verify Ollama is running and mGBA window is found.
2.  **Gameplay Loop**: Run the agent and watch it play (or fail to play) the first 5 minutes of the game.
3.  **Video Check**: Run the video generator and verify the output video contains the game footage and overlaid text.
