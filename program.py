import sys
import os
from scripts.app import App

# Built .exe files are considered "frozen", thus os.path.abspath() method would not work with them.
ROOT_PATH = os.path.abspath(r"./") if not getattr(sys, 'frozen', False) else os.path.dirname(sys.executable)
CONFIG_PATH = os.path.join(ROOT_PATH, "Config.json")
APP_ICON_PATH = os.path.join(ROOT_PATH, "resources", "app_icon.ico")
FONT_PATH = os.path.join(ROOT_PATH, "resources", "LiberationSans-Regular.ttf")
FFMPEG_NAME = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
FFMPEG_PATH = os.path.join(ROOT_PATH, "ffmpeg", FFMPEG_NAME)
FFPROBE_NAME = "ffprobe.exe" if sys.platform == "win32" else "ffprobe"
FFPROBE_PATH = os.path.join(ROOT_PATH, "ffmpeg", FFPROBE_NAME)
README_PATH = os.path.join(ROOT_PATH, "README.md")

REPO_URL = r"https://github.com/OlegDJ/memento_data"

if __name__ == "__main__":
    app = App(ROOT_PATH, CONFIG_PATH, APP_ICON_PATH, FONT_PATH, FFMPEG_PATH, FFPROBE_PATH, README_PATH, REPO_URL)
    app.build()
