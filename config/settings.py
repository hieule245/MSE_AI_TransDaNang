"""
Configuration settings for MSE AI Traffic Analysis Project
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project Paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
INPUT_DIR = DATA_DIR / "input"
OUTPUT_DIR = DATA_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"
MODELS_DIR = BASE_DIR / "models"

# Create directories if they don't exist
for directory in [INPUT_DIR, OUTPUT_DIR, LOGS_DIR, MODELS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://vasjztdhwkydyyoepmja.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "sb_publishable_HsuYQn58KjJqHD2lZblOGg_K6SE-4m2")
SUPABASE_TABLE = os.getenv("SUPABASE_TABLE", "traffic_data")

# Video Configuration
VIDEO_SOURCE = os.getenv("VIDEO_SOURCE", "0")  # 0 for webcam, or path/URL
FRAME_WIDTH = int(os.getenv("FRAME_WIDTH", "1280"))
FRAME_HEIGHT = int(os.getenv("FRAME_HEIGHT", "720"))
FRAME_SKIP = int(os.getenv("FRAME_SKIP", "2"))  # Process every N frames

# Model Configuration
MODEL_PATH = os.getenv("MODEL_PATH", str(MODELS_DIR / "yolov8n.pt"))
MODEL_TYPE = os.getenv("MODEL_TYPE", "yolov8")
DETECTION_CONFIDENCE = float(os.getenv("DETECTION_CONFIDENCE", "0.5"))
IOU_THRESHOLD = float(os.getenv("IOU_THRESHOLD", "0.45"))

# Vehicle Classes (COCO dataset)
VEHICLE_CLASSES = {
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
    1: "bicycle"
}

# Analysis Configuration
SAVE_INTERVAL = int(os.getenv("SAVE_INTERVAL", "300"))  # 5 minutes in seconds
TRAFFIC_DENSITY_ZONES = {
    "low": (0, 5),
    "medium": (6, 15),
    "high": (16, 30),
    "very_high": (31, float('inf'))
}

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = LOGS_DIR / "traffic_ai.log"
LOG_ROTATION = "1 day"
LOG_RETENTION = "30 days"

# Application Settings
APP_NAME = "MSE AI Traffic Da Nang"
APP_VERSION = "1.0.0"
TIMEZONE = "Asia/Ho_Chi_Minh"
