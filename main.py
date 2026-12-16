"""
Entry Point Utama: Sistem Monitoring Webcam IoT -> Google Drive
Mengambil gambar dari webcam setiap 5 menit (300 detik) dan mengunggahnya ke Google Drive.
"""

import sys
import time
from googleapiclient.errors import HttpError

from config.settings import (
    ADD_TIMESTAMP_OVERLAY,
    AUTH_MODE,
    CAMERA_INDEX,
    CAPTURE_INTERVAL_SECONDS,
    CAPTURES_DIR,
    CREDENTIALS_DIR,
    DELETE_LOCAL_AFTER_UPLOAD,
    GDRIVE_FOLDER_ID,
    GDRIVE_FOLDER_NAME,
    IMAGE_QUALITY,
    LOG_FILE,
    OAUTH_CREDENTIALS_FILE,
    OAUTH_TOKEN_FILE,
    SCOPES,
    SERVICE_ACCOUNT_FILE,
    WARMUP_FRAMES,
)
from src.camera_capture import capture_webcam_image
from src.gdrive_uploader import GoogleDriveUploader
from src.logger_setup import setup_logger


def main():
    logger = setup_logger(LOG_FILE)
    CREDENTIALS_DIR.mkdir(parents=True, exist_ok=True)
    CAPTURES_DIR.mkdir(parents=True, exist_ok=True)

    logger.info("=== Memulai Sistem Monitoring Webcam IoT -> Google Drive ===")
    logger.info(f"Interval pengambilan gambar: setiap {CAPTURE_INTERVAL_SECONDS} detik")

    try:
        uploader = GoogleDriveUploader(
            scopes=SCOPES,
            auth_mode=AUTH_MODE,
            oauth_credentials_file=OAUTH_CREDENTIALS_FILE,
            oauth_token_file=OAUTH_TOKEN_FILE,
            service_account_file=SERVICE_ACCOUNT_FILE,
        )
        target_folder_id = uploader.get_or_create_folder(
            folder_name=GDRIVE_FOLDER_NAME,
            folder_id=GDRIVE_FOLDER_ID,
        )
    except Exception as exc:
        logger.critical(f"Inisialisasi Google Drive gagal: {exc}")
        sys.exit(1)

    cycle_count = 0
    while True:
        cycle_count += 1
        start_time = time.monotonic()
        logger.info(f"--- Siklus Pengambilan #{cycle_count} ---")

        try:
            image_path = capture_webcam_image(
                output_dir=CAPTURES_DIR,
                camera_index=CAMERA_INDEX,
                warmup_frames=WARMUP_FRAMES,
                image_quality=IMAGE_QUALITY,
                add_timestamp=ADD_TIMESTAMP_OVERLAY,
            )
            uploader.upload_image(filepath=image_path, folder_id=target_folder_id)

            if DELETE_LOCAL_AFTER_UPLOAD and image_path.exists():
                image_path.unlink()
                logger.info(f"File lokal dihapus setelah upload: {image_path.name}")

        except HttpError as http_err:
            logger.error(f"Gagal mengunggah ke Google Drive (HTTP Error): {http_err}")
        except Exception as err:
            logger.error(f"Terjadi kesalahan pada siklus #{cycle_count}: {err}")

        elapsed = time.monotonic() - start_time
        sleep_duration = max(0.0, CAPTURE_INTERVAL_SECONDS - elapsed)
        logger.info(
            f"Menunggu {sleep_duration:.1f} detik hingga pengambilan berikutnya... (Tekan Ctrl+C untuk berhenti)"
        )

        try:
            time.sleep(sleep_duration)
        except KeyboardInterrupt:
            logger.info("Program dihentikan oleh pengguna (Ctrl+C).")
            break


if __name__ == "__main__":
    main()
