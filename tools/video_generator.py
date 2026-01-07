import json
import argparse
import subprocess
import os
from pathlib import Path
import cv2
import numpy as np

def create_video(session_path, output_file="output.mp4", fps=1):
    session_dir = Path(session_path)
    log_file = session_dir / "log.jsonl"
    images_dir = session_dir / "images"

    if not log_file.exists():
        print(f"Log file not found: {log_file}")
        return

    frames = []
    with open(log_file, "r") as f:
        for line in f:
            frames.append(json.loads(line))

    if not frames:
        print("No frames found in log.")
        return

    # Determine video properties from first frame
    first_img_path = images_dir / frames[0]["image_file"]
    first_img = cv2.imread(str(first_img_path))
    if first_img is None:
        print("Could not read first image.")
        return

    height, width, _ = first_img.shape

    # Define text area size (sidebar)
    text_width = 400
    video_width = width + text_width
    video_height = height

    # We will use simple opencv video writer directly since it's easier than piping to ffmpeg for adding text manually
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_file, fourcc, fps, (video_width, video_height))

    print(f"Generating video with {len(frames)} frames...")

    for data in frames:
        img_path = images_dir / data["image_file"]
        img = cv2.imread(str(img_path))

        if img is None:
            continue

        # Create canvas
        canvas = np.zeros((video_height, video_width, 3), dtype=np.uint8)
        canvas[:height, :width] = img

        # Add Text Sidebar
        sidebar = canvas[:, width:]
        sidebar[:] = (30, 30, 30) # Dark gray background

        # Draw Text
        font = cv2.FONT_HERSHEY_SIMPLEX
        y = 30
        line_height = 20

        # Thought Bubble
        thought = data.get("thought", "")
        action = data.get("action", "")

        lines = [
            f"Action: {action}",
            "",
            "Thought:",
        ]

        # Wrap thought text
        words = thought.split()
        current_line = ""
        for word in words:
            if len(current_line + word) * 10 > text_width: # Approx width check
                lines.append(current_line)
                current_line = word + " "
            else:
                current_line += word + " "
        lines.append(current_line)

        for line in lines:
            cv2.putText(canvas, line, (width + 10, y), font, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
            y += line_height

        out.write(canvas)

    out.release()
    print(f"Video saved to {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("session_path", help="Path to the session directory (e.g., logs/2023...)")
    parser.add_argument("--output", default="gameplay.mp4", help="Output video filename")
    parser.add_argument("--fps", type=int, default=2, help="Frames per second")

    args = parser.parse_args()
    create_video(args.session_path, args.output, args.fps)
