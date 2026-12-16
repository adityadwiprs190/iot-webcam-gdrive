"""
Modul Pengambilan Gambar dari Webcam Menggunakan OpenCV
"""

import logging
import time
from datetime import datetime
from pathlib import Path

import cv2

logger = logging.getLogger("IoTWebcamDrive")


def capture_webcam_image(
    output_dir: Path,
    camera_index: int = 0,
    warmup_frames: int = 8,
    image_quality: int = 90,
    add_timestamp: bool = True,
) -> Path:
    """
    Membuka webcam, membuang frame awal untuk kalibrasi pencahayaan,
    mengambil 1 frame gambar, menambahkan timestamp (opsional), lalu menyimpannya.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():
        raise RuntimeError(
            f"Gagal membuka webcam pada indeks {camera_index}. Pastikan perangkat kamera terhubung."
        )

    try:
        for _ in range(warmup_frames):
            cap.read()
            time.sleep(0.05)

        ret, frame = cap.read()
        if not ret or frame is None:
            raise RuntimeError("Gagal membaca frame gambar dari webcam.")

        now = datetime.now()
        timestamp_str = now.strftime("%Y-%m-%d %H:%M:%S")
        filename = f"iot_cam_{now.strftime('%Y%m%d_%H%M%S')}.jpg"
        filepath = output_dir / filename

        if add_timestamp:
            cv2.rectangle(frame, (10, 10), (330, 45), (0, 0, 0), -1)
            cv2.putText(
                frame,
                timestamp_str,
                (18, 34),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
                cv2.LINE_AA,
            )

        cv2.imwrite(str(filepath), frame, [int(cv2.IMWRITE_JPEG_QUALITY), image_quality])
        logger.info(f"Gambar berhasil diambil dan disimpan: {filepath}")
        return filepath
    finally:
        cap.release()
