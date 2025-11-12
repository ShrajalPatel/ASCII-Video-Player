import cv2
import os
import time
import numpy as np
import shutil
from threading import Thread
from moviepy.editor import VideoFileClip
from playsound3 import playsound
import tempfile

def rgb_to_ansi(r, g, b):
    """Convert RGB color to ANSI escape code for truecolor terminal output"""
    return f"\033[38;2;{r};{g};{b}m"

def convert_frame_to_ascii_color(frame, width=80, max_height=None):
    """Convert a frame to colored ASCII art using pixel brightness and color"""
    ascii_chars = " .:-=+*#%@"
    aspect_ratio = 0.55
    height = int(frame.shape[0] * width / frame.shape[1] * aspect_ratio)
    if height == 0:
        height = 1
    if max_height and height > max_height:
        height = max_height

    resized_frame = cv2.resize(frame, (width, height))
    gray = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2GRAY)
    normalized = gray / 255.0

    ascii_frame = ""
    for y in range(height):
        for x in range(width):
            pixel = normalized[y, x]
            b, g, r = resized_frame[y, x]
            char_index = int(pixel * (len(ascii_chars) - 1))
            char = ascii_chars[char_index]
            ascii_frame += f"{rgb_to_ansi(r, g, b)}{char}\033[0m"
        ascii_frame += "\n"
    return ascii_frame

def convert_frame_to_ascii_gray(frame, width=80, max_height=None):
    """Fallback grayscale version"""
    ascii_chars = " .:-=+*#%@"
    aspect_ratio = 0.55
    height = int(frame.shape[0] * width / frame.shape[1] * aspect_ratio)
    if height == 0:
        height = 1
    if max_height and height > max_height:
        height = max_height

    resized_frame = cv2.resize(frame, (width, height))
    gray = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2GRAY)
    normalized = gray / 255.0

    ascii_frame = ""
    for row in normalized:
        for pixel in row:
            index = int(pixel * (len(ascii_chars) - 1))
            ascii_frame += ascii_chars[index]
        ascii_frame += "\n"
    return ascii_frame

def play_audio(video_path):
    """Extract and play audio from the video in a background thread"""
    try:
        video_clip = VideoFileClip(video_path)
        audio_temp_path = tempfile.mktemp(suffix=".mp3")
        video_clip.audio.write_audiofile(audio_temp_path, verbose=False, logger=None)
        Thread(target=lambda: playsound(audio_temp_path), daemon=True).start()
    except Exception as e:
        print(f"⚠️ Audio playback error: {e}")

def play_video_in_terminal(video_path, width=80, fps=30, auto_fit=True, color=True):
    """Play a video in the terminal using colored ASCII characters"""
    if not os.path.exists(video_path):
        print(f"❌ Error: Video file '{video_path}' not found.")
        return

    term_size = shutil.get_terminal_size((80, 24))
    max_width, max_height = term_size.columns, term_size.lines - 2

    if auto_fit:
        width = min(width, max_width)

    cap = cv2.VideoCapture(video_path)
    video_fps = cap.get(cv2.CAP_PROP_FPS)
    frame_delay = 1.0 / video_fps if video_fps > 0 else (1.0 / fps if fps > 0 else 1.0 / 30)

    play_audio(video_path)  # 🔊 Start background audio

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if color:
                ascii_art = convert_frame_to_ascii_color(frame, width, max_height=max_height)
            else:
                ascii_art = convert_frame_to_ascii_gray(frame, width, max_height=max_height)

            os.system('cls' if os.name == 'nt' else 'clear')
            print(ascii_art)
            time.sleep(frame_delay)

    except KeyboardInterrupt:
        print("\n🛑 Video playback interrupted.")
    finally:
        cap.release()

if __name__ == "__main__":
    video_path = input("🎥 Enter path to video file: ").strip()
    try:
        width = int(input("🖥️  Enter terminal width (default 80): ") or "80")
    except ValueError:
        width = 80
    try:
        fps = int(input("🎞️  Enter FPS (default: use video FPS): ") or "0")
    except ValueError:
        fps = 0

    color_mode = input("🌈 Enable color mode? (y/n): ").strip().lower() == 'y'
    play_video_in_terminal(video_path, width, fps, auto_fit=True, color=color_mode)
