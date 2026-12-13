"""
Klinik Sehat Cloud - Sistem Informasi Manajemen Klinik berbasis web (cloud-ready)
Framework : Flask (Python)
Database  : SQLite (file klinik.db)  -> bisa diganti ke MySQL/PostgreSQL saat deploy
"""
import os
import sqlite3
from functools import wraps

from flask import (Flask, g, render_template, request, redirect, url_for,
                   session, flash, jsonify, abort)
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# Di cloud, lokasi database & secret key diambil dari environment variable
DATABASE = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "klinik.db"))

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "ganti-dengan-kunci-rahasia-anda")


# ----------------------------------------------------------------
# 1. KONEKSI DATABASE
# ----------------------------------------------------------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, args=(), one=False):
    cur = get_db().execute(sql, args)
    rows = cur.fetchall()
    return (rows[0] if rows else None) if one else rows


def execute(sql, args=()):
    db = get_db()
    cur = db.execute(sql, args)
    db.commit()
    return cur.lastrowid


def init_db():
    """Membuat tabel + data contoh + akun default."""
    db = sqlite3.connect(DATABASE)
    with open(os.path.join(BASE_DIR, "schema.sql"), encoding="utf-8") as f:
        db.executescript(f.read())
    db.execute("INSERT INTO users (username,password,nama,role) VALUES (?,?,?,?)",
               ("admin", generate_password_hash("admin123"), "Administrator", "admin"))
    db.execute("INSERT INTO users (username,password,nama,role) VALUES (?,?,?,?)",
               ("petugas", generate_password_hash("petugas123"), "Petugas Pendaftaran", "petugas"))
    db.commit()
    db.close()


# ----------------------------------------------------------------
# 2. KONFIGURASI MODUL CRUD (satu konfigurasi -> satu modul lengkap)
# ----------------------------------------------------------------
JK = ["Laki-laki", "Perempuan"]
STATUS = ["Menunggu", "Dikonfirmasi", "Selesai", "Batal"]

ENTITIES = {
    "pasien": {
        "judul": "Data Pasien", "tabel": "pasien", "ikon": "🧑‍🤝‍🧑",
        "kolom": [("id", "ID"), ("nama", "Nama"), ("nik", "NIK"), ("jenis_kelamin", "JK"),
                  ("telepon", "Telepon"), ("alamat", "Alamat")],
        "sql": "SELECT * FROM pasien ORDER BY id DESC",
        "field": [
            ("nama", "Nama Lengkap", "text", True),
            ("nik", "NIK", "text", False),
            ("tgl_lahir", "Tanggal Lahir", "date", False),
            ("jenis_kelamin", "Jenis Kelamin", ("select", JK), True),
            ("telepon", "No. Telepon", "text", False),
            ("alamat", "Alamat", "textarea", False),
        ],
    },
    "dokter": {
        "judul": "Data Dokter", "tabel": "dokter", "ikon": "🩺",
        "kolom": [("id", "ID"), ("nama", "Nama"), ("spesialis", "Spesialis"),
                  ("telepon", "Telepon"), ("jadwal_praktik", "Jadwal Praktik")],
        "sql": "SELECT * FROM dokter ORDER BY id DESC",
        "field": [
            ("nama", "Nama Dokter", "text", True),
            ("spesialis", "Spesialis", "text", True),
            ("telepon", "No. Telepon", "text", False),
            ("jadwal_praktik", "Jadwal Praktik", "text", False),
        ],
    },
    "janji": {
        "judul": "Janji Temu", "tabel": "janji", "ikon": "📅",
        "kolom": [("id", "ID"), ("tanggal", "Tanggal"), ("jam", "Jam"), ("pasien", "Pasien"),
                  ("dokter", "Dokter"), ("keluhan", "Keluhan"), ("status", "Status")],
        "sql": """SELECT j.*, p.nama AS pasien, d.nama AS dokter FROM janji j
                  JOIN pasien p ON p.id=j.pasien_id JOIN dokter d ON d.id=j.dokter_id
                  ORDER BY j.tanggal DESC, j.jam""",
        "field": [
            ("pasien_id", "Pasien", ("ref", "SELECT id, nama AS label FROM pasien ORDER BY nama"), True),
            ("dokter_id", "Dokter", ("ref", "SELECT id, nama||' ('||spesialis||')' AS label FROM dokter ORDER BY nama"), True),
            ("tanggal", "Tanggal", "date", True),
            ("jam", "Jam", "time", True),
            ("keluhan", "Keluhan", "textarea", False),
            ("status", "Status", ("select", STATUS), True),
        ],
    },
    "rekam-medis": {
        "judul": "Rekam Medis", "tabel": "rekam_medis", "ikon": "📋",
        "kolom": [("id", "ID"), ("tanggal", "Tanggal"), ("pasien", "Pasien"), ("dokter", "Dokter"),
                  ("diagnosa", "Diagnosa"), ("resep", "Resep")],
        "sql": """SELECT r.*, p.nama AS pasien, d.nama AS dokter FROM rekam_medis r
                  JOIN pasien p ON p.id=r.pasien_id JOIN dokter d ON d.id=r.dokter_id
                  ORDER BY r.tanggal DESC, r.id DESC""",
        "field": [
            ("pasien_id", "Pasien", ("ref", "SELECT id, nama AS label FROM pasien ORDER BY nama"), True),
            ("dokter_id", "Dokter", ("ref", "SELECT id, nama AS label FROM dokter ORDER BY nama"), True),
            ("tanggal", "Tanggal Pemeriksaan", "date", True),
            ("diagnosa", "Diagnosa", "textarea", True),
            ("tindakan", "Tindakan", "textarea", False),
            ("resep", "Resep Obat", "textarea", False),
        ],
    },
    "obat": {
        "judul": "Stok Obat", "tabel": "obat", "ikon": "💊",
        "kolom": [("id", "ID"), ("nama_obat", "Nama Obat"), ("satuan", "Satuan"),
                  ("stok", "Stok"), ("harga", "Harga (Rp)")],
        "sql": "SELECT * FROM obat ORDER BY nama_obat",
        "field": [
            ("nama_obat", "Nama Obat", "text", True),
            ("satuan", "Satuan", "text", True),
            ("stok", "Stok", "number", True),
            ("harga", "Harga (Rp)", "number", True),
        ],
    },
}


def ambil_entitas(nama):
    cfg = ENTITIES.get(nama)
    if not cfg:
        abort(404)
    return cfg


def siapkan_field(cfg):
    """Mengisi opsi dropdown untuk field bertipe 'ref' dari database."""
    hasil = []
    for nama, label, tipe, wajib in cfg["field"]:
        opsi = None
        if isinstance(tipe, tuple):
            if tipe[0] == "select":
                opsi = [(v, v) for v in tipe[1]]
            elif tipe[0] == "ref":
                opsi = [(r["id"], r["label"]) for r in query(tipe[1])]
            tipe = "select"
        hasil.append({"nama": nama, "label": label, "tipe": tipe, "wajib": wajib, "opsi": opsi})
    return hasil


# ----------------------------------------------------------------
# 3. AUTENTIKASI
# ----------------------------------------------------------------
def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if "user" not in session:
            flash("Silakan login terlebih dahulu.", "warn")
            return redirect(url_for("login", next=request.path))
        return f(*a, **kw)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if session.get("role") != "admin":
            flash("Hanya admin yang boleh menghapus data.", "error")
            return redirect(request.referrer or url_for("dashboard"))
        return f(*a, **kw)
    return wrapper


@app.context_processor
def inject_globals():
    return {"entities": ENTITIES, "user": session.get("user"), "role": session.get("role")}


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = query("SELECT * FROM users WHERE username=?", (request.form["username"].strip(),), one=True)
        if u and check_password_hash(u["password"], request.form["password"]):
            session.clear()
            session["user"], session["role"] = u["nama"], u["role"]
            return redirect(request.args.get("next") or url_for("dashboard"))
        flash("Username atau password salah.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Anda telah logout.", "ok")
    return redirect(url_for("index"))


# ----------------------------------------------------------------
# 4. HALAMAN PUBLIK (landing page + pendaftaran online pasien)
# ----------------------------------------------------------------
@app.route("/")
def index():
    dokter = query("SELECT * FROM dokter ORDER BY nama")
    return render_template("index.html", dokter=dokter)


@app.route("/daftar-online", methods=["GET", "POST"])
def daftar_online():
    dokter = query("SELECT * FROM dokter ORDER BY nama")
    if request.method == "POST":
        f = request.form
        nik = f["nik"].strip() or None
        pasien = query("SELECT id FROM pasien WHERE nik=?", (nik,), one=True) if nik else None
        if pasien:
            pid = pasien["id"]
        else:
            pid = execute("INSERT INTO pasien (nama,nik,tgl_lahir,jenis_kelamin,telepon,alamat) VALUES (?,?,?,?,?,?)",
                          (f["nama"], nik, f["tgl_lahir"], f["jenis_kelamin"], f["telepon"], f["alamat"]))
        execute("INSERT INTO janji (pasien_id,dokter_id,tanggal,jam,keluhan,status) VALUES (?,?,?,?,?,'Menunggu')",
                (pid, f["dokter_id"], f["tanggal"], f["jam"], f["keluhan"]))
        flash("Pendaftaran berhasil! Petugas kami akan mengkonfirmasi jadwal Anda.", "ok")
        return redirect(url_for("daftar_online"))
    return render_template("daftar_online.html", dokter=dokter)


# ----------------------------------------------------------------
# 5. DASHBOARD
# ----------------------------------------------------------------
def hitung_statistik():
    return {
        "total_pasien": query("SELECT COUNT(*) c FROM pasien", one=True)["c"],
        "total_dokter": query("SELECT COUNT(*) c FROM dokter", one=True)["c"],
        "janji_hari_ini": query("SELECT COUNT(*) c FROM janji WHERE tanggal=date('now')", one=True)["c"],
        "janji_menunggu": query("SELECT COUNT(*) c FROM janji WHERE status='Menunggu'", one=True)["c"],
        "total_rekam_medis": query("SELECT COUNT(*) c FROM rekam_medis", one=True)["c"],
        "obat_menipis": query("SELECT COUNT(*) c FROM obat WHERE stok<=10", one=True)["c"],
    }


@app.route("/dashboard")
@login_required
def dashboard():
    janji_hari_ini = query("""SELECT j.*, p.nama AS pasien, d.nama AS dokter FROM janji j
                              JOIN pasien p ON p.id=j.pasien_id JOIN dokter d ON d.id=j.dokter_id
                              WHERE j.tanggal=date('now') ORDER BY j.jam""")
    obat_menipis = query("SELECT * FROM obat WHERE stok<=10 ORDER BY stok")
    per_status = query("SELECT status, COUNT(*) jumlah FROM janji GROUP BY status")
    return render_template("dashboard.html", stat=hitung_statistik(),
                           janji_hari_ini=janji_hari_ini, obat_menipis=obat_menipis,
                           per_status=per_status)


# ----------------------------------------------------------------
# 6. CRUD GENERIK  (/pasien, /dokter, /janji, /rekam-medis, /obat)
# ----------------------------------------------------------------
@app.route("/<entitas>")
@login_required
def daftar(entitas):
    cfg = ambil_entitas(entitas)
    cari = request.args.get("q", "").strip().lower()
    baris = query(cfg["sql"])
    if cari:
        baris = [r for r in baris if cari in " ".join(str(v) for v in dict(r).values()).lower()]
    return render_template("list.html", cfg=cfg, key=entitas, baris=baris, cari=cari)


@app.route("/<entitas>/tambah", methods=["GET", "POST"])
@login_required
def tambah(entitas):
    cfg = ambil_entitas(entitas)
    if request.method == "POST":
        nama = [f[0] for f in cfg["field"]]
        nilai = [request.form.get(n, "").strip() or None for n in nama]
        try:
            execute(f"INSERT INTO {cfg['tabel']} ({','.join(nama)}) VALUES ({','.join('?'*len(nama))})", nilai)
            flash("Data berhasil ditambahkan.", "ok")
            return redirect(url_for("daftar", entitas=entitas))
        except sqlite3.IntegrityError as e:
            flash(f"Gagal menyimpan: {e}", "error")
    return render_template("form.html", cfg=cfg, key=entitas, field=siapkan_field(cfg), data={}, mode="Tambah")


@app.route("/<entitas>/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit(entitas, id):
    cfg = ambil_entitas(entitas)
    data = query(f"SELECT * FROM {cfg['tabel']} WHERE id=?", (id,), one=True) or abort(404)
    if request.method == "POST":
        nama = [f[0] for f in cfg["field"]]
        nilai = [request.form.get(n, "").strip() or None for n in nama]
        try:
            execute(f"UPDATE {cfg['tabel']} SET {','.join(n+'=?' for n in nama)} WHERE id=?", nilai + [id])
            flash("Data berhasil diperbarui.", "ok")
            return redirect(url_for("daftar", entitas=entitas))
        except sqlite3.IntegrityError as e:
            flash(f"Gagal menyimpan: {e}", "error")
    return render_template("form.html", cfg=cfg, key=entitas, field=siapkan_field(cfg), data=data, mode="Edit")


@app.route("/<entitas>/<int:id>/hapus", methods=["POST"])
@login_required
@admin_required
def hapus(entitas, id):
    cfg = ambil_entitas(entitas)
    execute(f"DELETE FROM {cfg['tabel']} WHERE id=?", (id,))
    flash("Data berhasil dihapus.", "ok")
    return redirect(url_for("daftar", entitas=entitas))


# ----------------------------------------------------------------
# 7. REST API (ciri layanan cloud: data bisa diakses aplikasi lain)
# ----------------------------------------------------------------
@app.route("/api/statistik")
@login_required
def api_statistik():
    return jsonify(hitung_statistik())


@app.route("/api/dokter")
def api_dokter():
    """Endpoint publik: daftar dokter & jadwal (boleh dipakai aplikasi lain)."""
    return jsonify([dict(r) for r in query("SELECT id,nama,spesialis,jadwal_praktik FROM dokter")])


@app.route("/health")
def health():
    """Dipakai platform cloud untuk memeriksa apakah aplikasi hidup."""
    return jsonify(status="ok")


# ----------------------------------------------------------------
# 8. MENJALANKAN APLIKASI
# ----------------------------------------------------------------
if not os.path.exists(DATABASE):
    init_db()          # otomatis buat database saat pertama kali jalan

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
