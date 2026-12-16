"""
Konfigurasi Terpusat Sistem Monitoring Webcam IoT -> Google Drive
"""

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent.parent

CAPTURES_DIR = BASE_DIR / "captures"
LOGS_DIR = BASE_DIR / "logs"
CREDENTIALS_DIR = BASE_DIR / "credentials"
CAPTURE_INTERVAL_SECONDS = int(os.getenv("CAPTURE_INTERVAL_SECONDS", "300"))  
CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", "0"))                          
WARMUP_FRAMES = int(os.getenv("WARMUP_FRAMES", "8"))                        
IMAGE_QUALITY = int(os.getenv("IMAGE_QUALITY", "90"))                       
ADD_TIMESTAMP_OVERLAY = os.getenv("ADD_TIMESTAMP_OVERLAY", "true").lower() == "true"
DELETE_LOCAL_AFTER_UPLOAD = os.getenv("DELETE_LOCAL_AFTER_UPLOAD", "false").lower() == "true"
SCOPES = ["https://www.googleapis.com/auth/drive.file"]
AUTH_MODE = os.getenv("AUTH_MODE", "oauth").strip().lower()  
OAUTH_CREDENTIALS_FILE = CREDENTIALS_DIR / "credentials.json"
OAUTH_TOKEN_FILE = CREDENTIALS_DIR / "token.json"
SERVICE_ACCOUNT_FILE = CREDENTIALS_DIR / "service_account.json"
GDRIVE_FOLDER_NAME = os.getenv("GDRIVE_FOLDER_NAME", "IoT_Webcam_Captures")
GDRIVE_FOLDER_ID = os.getenv("GDRIVE_FOLDER_ID", "")
LOG_FILE = LOGS_DIR / "iot_webcam.log"
