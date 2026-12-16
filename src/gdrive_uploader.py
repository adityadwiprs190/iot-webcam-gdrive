"""
Modul Autentikasi dan Pengunggahan File ke Google Drive API v3
"""

import logging
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

logger = logging.getLogger("IoTWebcamDrive")


class GoogleDriveUploader:
    """Mengelola koneksi, folder tujuan, dan upload file gambar ke Google Drive."""

    def __init__(
        self,
        scopes: list[str],
        auth_mode: str = "oauth",
        oauth_credentials_file: Path | None = None,
        oauth_token_file: Path | None = None,
        service_account_file: Path | None = None,
    ):
        self.scopes = scopes
        self.auth_mode = auth_mode
        self.oauth_credentials_file = oauth_credentials_file
        self.oauth_token_file = oauth_token_file
        self.service_account_file = service_account_file
        self.service = self._authenticate()

    def _authenticate(self):
        if self.auth_mode == "service_account":
            if not self.service_account_file or not self.service_account_file.exists():
                raise FileNotFoundError(
                    f"File Service Account tidak ditemukan di: {self.service_account_file}"
                )
            creds = service_account.Credentials.from_service_account_file(
                str(self.service_account_file), scopes=self.scopes
            )
            logger.info("Autentikasi Google Drive menggunakan Service Account berhasil.")
            return build("drive", "v3", credentials=creds)

        creds = None
        if self.oauth_token_file and self.oauth_token_file.exists():
            creds = Credentials.from_authorized_user_file(str(self.oauth_token_file), self.scopes)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                logger.info("Memperbarui token akses Google Drive yang kedaluwarsa...")
                creds.refresh(Request())
            else:
                if not self.oauth_credentials_file or not self.oauth_credentials_file.exists():
                    raise FileNotFoundError(
                        f"File OAuth credentials tidak ditemukan di: {self.oauth_credentials_file}"
                    )
                logger.info("Membuka browser untuk autentikasi OAuth pertama kali...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.oauth_credentials_file), self.scopes
                )
                creds = flow.run_local_server(port=0)

            if self.oauth_token_file:
                self.oauth_token_file.parent.mkdir(parents=True, exist_ok=True)
                self.oauth_token_file.write_text(creds.to_json(), encoding="utf-8")
                logger.info(f"Token tersimpan di: {self.oauth_token_file}")

        return build("drive", "v3", credentials=creds)

    def get_or_create_folder(self, folder_name: str, folder_id: str = "") -> str:
        """Mengembalikan ID folder Google Drive tujuan atau membuatnya jika belum ada."""
        if folder_id.strip():
            return folder_id.strip()

        query = (
            f"name = '{folder_name}' and "
            "mimeType = 'application/vnd.google-apps.folder' and "
            "trashed = false"
        )
        results = (
            self.service.files()
            .list(q=query, spaces="drive", fields="files(id, name)", pageSize=1)
            .execute()
        )
        files = results.get("files", [])

        if files:
            existing_id = files[0]["id"]
            logger.info(f"Menggunakan folder Google Drive yang ada: '{folder_name}' (ID: {existing_id})")
            return existing_id

        folder_metadata = {
            "name": folder_name,
            "mimeType": "application/vnd.google-apps.folder",
        }
        created_folder = self.service.files().create(body=folder_metadata, fields="id").execute()
        new_id = created_folder.get("id")
        logger.info(f"Folder baru dibuat di Google Drive: '{folder_name}' (ID: {new_id})")
        return new_id

    def upload_image(self, filepath: Path, folder_id: str) -> dict:
        """Mengunggah file gambar JPEG ke folder Google Drive tujuan."""
        file_metadata = {
            "name": filepath.name,
            "parents": [folder_id],
        }
        media = MediaFileUpload(str(filepath), mimetype="image/jpeg", resumable=True)

        uploaded_file = (
            self.service.files()
            .create(body=file_metadata, media_body=media, fields="id, name, webViewLink")
            .execute()
        )
        logger.info(
            f"Sukses upload ke Google Drive -> Nama: {uploaded_file.get('name')} | "
            f"ID: {uploaded_file.get('id')}"
        )
        return uploaded_file
