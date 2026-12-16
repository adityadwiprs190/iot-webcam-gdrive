# Sistem Monitoring Webcam IoT ke Google Drive

Program Python modular berbasis OpenCV dan Google Drive API v3 untuk mengambil gambar dari webcam secara otomatis setiap **5 menit (300 detik)**, menambahkan *timestamp* pada hasil tangkapan, dan mengunggahnya ke Google Drive.

## Fitur Utama

* **Pengambilan Gambar Terjadwal:** Mengambil foto secara otomatis setiap 300 detik (5 menit) dengan perhitungan jeda presisi berbasis `time.monotonic()`.
* **Kalibrasi Pencahayaan Otomatis:** Membuang beberapa frame awal (*warm-up frames*) sebelum memotret agar sensor *auto-exposure* kamera stabil.
* **Timestamp Overlay:** Menyematkan stempel tanggal dan waktu (`YYYY-MM-DD HH:MM:SS`) di pojok kiri atas gambar.
* **Integrasi Google Drive Otomatis:** Membuat folder tujuan (`IoT_Webcam_Captures`) secara otomatis di Google Drive jika belum tersedia.
* **Otentikasi OAuth 2.0 Persisten:** Menyimpan sesi ke `credentials/token.json` setelah login pertama kali dan memperbarui *access token* secara otomatis tanpa interaksi browser.
* **Pencatatan Log Lengkap:** Menyimpan riwayat aktivitas dan penanganan error ke konsol serta file `logs/iot_webcam.log`.

---

## Struktur Direktori Proyek

```text
iot-webcam-gdrive/
├── config/
│   ├── __init__.py             # Inisialisasi paket konfigurasi
│   └── settings.py             # Parameter terpusat (interval, kamera, path, Google Drive)
├── src/
│   ├── __init__.py             # Inisialisasi paket modul utama
│   ├── camera_capture.py       # Modul pengambilan gambar webcam & timestamp overlay
│   ├── gdrive_uploader.py      # Modul autentikasi & unggah gambar ke Google Drive API v3
│   └── logger_setup.py         # Modul pencatatan aktivitas ke konsol dan file log
├── credentials/
│   └── .gitkeep                # Direktori penempatan credentials.json & token.json (diabaikan Git)
├── captures/
│   └── .gitkeep                # Direktori penyimpanan sementara hasil tangkapan kamera (.jpg)
├── logs/
│   └── .gitkeep                # Direktori penyimpanan file log (iot_webcam.log)
├── main.py                     # Entry point utama penjadwalan otomatis setiap 5 menit
├── requirements.txt            # Daftar dependensi library Python
├── .env.example                # Template variabel lingkungan (opsional)
├── .gitignore                  # Proteksi agar kredensial & hasil foto tidak ikut ter-push ke Git
└── README.md                   # Dokumentasi proyek
```

---

## Prasyarat

* **Python 3.11** atau versi lebih baru
* Perangkat webcam (kamera bawaan laptop atau webcam USB eksternal)
* Akun Google dengan akses ke **Google Cloud Console**

---

## Langkah Instalasi & Konfigurasi

### 1. Clone Repositori & Siapkan Virtual Environment

```bash
git clone [https://github.com/adityadwiprs190/iot-webcam-gdrive.git](https://github.com/adityadwiprs190/iot-webcam-gdrive.git)
cd iot-webcam-gdrive
```

Buat dan aktifkan *virtual environment*:

* **Windows:**
  ```bash
  python -m venv .venv
  .venv\Scripts\activate
  ```
* **Linux / macOS / Raspberry Pi:**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

### 2. Instal Dependensi Python

```bash
pip install -r requirements.txt
```

### 3. Siapkan Kredensial Google Drive API (`credentials.json`)

> **Catatan Keamanan:** Demi keamanan, repositori publik ini tidak menyertakan file kredensial. Anda wajib membuat `credentials.json` sendiri melalui Google Cloud Console.

1. Buka [Google Cloud Console](https://console.cloud.google.com/) dan buat proyek baru (misalnya `IoT-Webcam-Monitor`).
2. Masuk ke **APIs & Services > Library**, cari **Google Drive API**, lalu klik **Enable**.
3. Konfigurasi **OAuth consent screen** (Google Auth Platform):
   * Klik **Get started**, isi **App name** dan **User support email**, lalu klik **Next**.
   * Pada bagian **Audience**, pilih **External**, lalu klik **Next**.
   * Masukkan email kontak Anda, centang persetujuan kebijakan, lalu klik **Create**.
   * Buka menu **Audience** di panel kiri, gulir ke bagian **Test users**, klik **+ Add users**, masukkan alamat Gmail Anda, dan klik **Save**.
4. Buat **OAuth Client ID**:
   * Masuk ke menu **Clients** (atau **APIs & Services > Credentials > + Create Credentials > OAuth client ID**).
   * Pilih **Application type: Desktop app**, beri nama klien, lalu klik **Create**.
   * Klik **Download JSON**, ubah nama file unduhan menjadi `credentials.json`, dan letakkan di dalam folder `credentials/`:
     ```text
     iot-webcam-gdrive/credentials/credentials.json
     ```

### 4. Konfigurasi Environment (Opsional)

Salin file `.env.example` menjadi `.env` jika ingin menyesuaikan pengaturan tanpa mengubah kode sumber:

```bash
cp .env.example .env
```

Isi konfigurasi bawaan pada `.env`:

```env
# Konfigurasi Interval & Kamera
CAPTURE_INTERVAL_SECONDS=300
CAMERA_INDEX=0
WARMUP_FRAMES=8
IMAGE_QUALITY=90
ADD_TIMESTAMP_OVERLAY=true
DELETE_LOCAL_AFTER_UPLOAD=false

# Konfigurasi Google Drive
AUTH_MODE=oauth
GDRIVE_FOLDER_NAME=IoT_Webcam_Captures
GDRIVE_FOLDER_ID=
```

* Ubah `CAMERA_INDEX=1` jika memakai webcam USB eksternal pada perangkat yang sudah memiliki kamera bawaan.
* Ubah `DELETE_LOCAL_AFTER_UPLOAD=true` jika dijalankan pada perangkat berkapasitas penyimpanan terbatas (seperti Raspberry Pi).

---

## Cara Menjalankan Program

Jalankan perintah berikut dari direktori utama proyek:

```bash
python main.py
```

1. **Otorisasi Pertama Kali:** Browser akan terbuka secara otomatis meminta izin akses Google Drive. Login menggunakan akun Gmail yang telah didaftarkan pada *Test users* dan setujui akses yang diminta.
2. **Sesi Otomatis:** Setelah otorisasi berhasil, file `credentials/token.json` akan terbentuk secara otomatis sehingga siklus berikutnya berjalan tanpa perlu login ulang.
3. **Hasil Eksekusi:**
   * Foto tersimpan secara lokal di `captures/iot_cam_YYYYMMDD_HHMMSS.jpg`.
   * Folder `IoT_Webcam_Captures` otomatis dibuat di Google Drive Anda dan terisi foto baru setiap 5 menit.
   * Log proses tercatat di `logs/iot_webcam.log`.
4. Tekan **`Ctrl + C`** di terminal untuk menghentikan program dengan aman.
