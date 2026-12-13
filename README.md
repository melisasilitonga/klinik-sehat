# Klinik Sehat Cloud
Sistem Informasi Manajemen Klinik berbasis web (cloud-ready) — Tugas Mata Kuliah Sistem Informasi Manajemen.

**Teknologi:** Python 3 + Flask · SQLite · HTML/CSS (Jinja2) · REST API · siap deploy ke cloud (Render / PythonAnywhere).

## Fitur
| Modul | Keterangan |
|---|---|
| Halaman publik | Landing page, daftar dokter, **pendaftaran pasien online** |
| Login | Role `admin` (boleh hapus data) dan `petugas` |
| Dashboard | Statistik, janji hari ini, peringatan stok obat menipis |
| Data Pasien, Dokter, Obat | CRUD + pencarian |
| Janji Temu | CRUD + status (Menunggu / Dikonfirmasi / Selesai / Batal) |
| Rekam Medis | Diagnosa, tindakan, resep per pasien |
| REST API | `/api/dokter` (publik), `/api/statistik` (login), `/health` |

## Struktur folder
```
klinik-sehat/
├── app.py              <- program utama (route, logika, koneksi database)
├── schema.sql          <- struktur tabel + data contoh (DATABASE)
├── requirements.txt    <- daftar library Python
├── Procfile            <- perintah menjalankan di cloud
├── static/style.css    <- tampilan (CSS)
└── templates/          <- halaman HTML
    ├── base.html  index.html  daftar_online.html  login.html
    └── dashboard.html  list.html  form.html
```

## Cara menjalankan di Visual Studio Code
1. Install **Python 3.10+** (python.org; centang *Add Python to PATH*) dan **VS Code**. Di VS Code pasang extension **Python** (Microsoft).
2. Ekstrak folder `klinik-sehat`, lalu di VS Code: **File → Open Folder** → pilih folder tersebut.
3. Buka terminal: **Terminal → New Terminal**.
4. Buat virtual environment:
   - Windows: `python -m venv venv` lalu `venv\Scripts\activate`
   - Mac/Linux: `python3 -m venv venv` lalu `source venv/bin/activate`
5. Install library: `pip install -r requirements.txt`
6. Jalankan: `python app.py`
7. Buka browser ke **http://127.0.0.1:5000**

Database `klinik.db` dibuat otomatis (dari `schema.sql`) saat pertama kali dijalankan.
Untuk mereset database ke data awal, hentikan server (Ctrl+C), hapus file `klinik.db`, lalu jalankan lagi.

**Akun login:** `admin / admin123` · `petugas / petugas123`

## Cara deploy ke cloud (Render.com — gratis)
1. Buat akun di github.com, upload folder proyek ini ke repository baru.
2. Buat akun di render.com → **New → Web Service** → hubungkan repository tadi.
3. Isi: **Runtime** `Python 3` · **Build Command** `pip install -r requirements.txt` · **Start Command** `gunicorn app:app`
4. Di **Environment** tambahkan `SECRET_KEY` = (teks acak panjang apa saja).
5. Klik **Deploy**. Setelah selesai, Render memberi URL publik `https://nama-anda.onrender.com`.

> Catatan: di paket gratis Render, file SQLite akan ter-reset saat server restart. Untuk data permanen, gunakan database cloud
> (mis. PostgreSQL/MySQL dari Render, Railway, atau Aiven) atau PythonAnywhere yang menyimpan file database secara permanen.

## Penjelasan singkat untuk laporan
- **Cloud computing:** aplikasi berjalan di server cloud (model **PaaS**), diakses lewat internet dari perangkat apa pun, dengan REST API dan endpoint `/health`.
- **Arsitektur:** *client (browser) → web server (Flask/gunicorn) → database*.
- **Keamanan:** password di-hash (Werkzeug), query memakai parameter (anti SQL Injection), akses halaman internal wajib login, hapus data hanya admin.
- **Relasi database:** `janji` dan `rekam_medis` memiliki foreign key ke `pasien` dan `dokter`.
