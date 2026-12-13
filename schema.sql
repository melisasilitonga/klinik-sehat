-- ============================================================
-- SKEMA DATABASE: Sistem Informasi Klinik "Klinik Sehat Cloud"
-- Database: SQLite (file klinik.db dibuat otomatis oleh app.py)
-- ============================================================

DROP TABLE IF EXISTS rekam_medis;
DROP TABLE IF EXISTS janji;
DROP TABLE IF EXISTS obat;
DROP TABLE IF EXISTS dokter;
DROP TABLE IF EXISTS pasien;
DROP TABLE IF EXISTS users;

-- Akun yang bisa login ke sistem (admin / petugas)
CREATE TABLE users (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    username  TEXT NOT NULL UNIQUE,
    password  TEXT NOT NULL,                       -- disimpan dalam bentuk hash
    nama      TEXT NOT NULL,
    role      TEXT NOT NULL DEFAULT 'petugas'      -- 'admin' atau 'petugas'
);

CREATE TABLE pasien (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    nama           TEXT NOT NULL,
    nik            TEXT UNIQUE,
    tgl_lahir      TEXT,
    jenis_kelamin  TEXT CHECK (jenis_kelamin IN ('Laki-laki','Perempuan')),
    alamat         TEXT,
    telepon        TEXT,
    dibuat_pada    TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE dokter (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    nama           TEXT NOT NULL,
    spesialis      TEXT NOT NULL,
    telepon        TEXT,
    jadwal_praktik TEXT
);

CREATE TABLE obat (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    nama_obat  TEXT NOT NULL,
    satuan     TEXT NOT NULL,
    stok       INTEGER NOT NULL DEFAULT 0,
    harga      INTEGER NOT NULL DEFAULT 0
);

-- Janji temu / pendaftaran kunjungan
CREATE TABLE janji (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    pasien_id  INTEGER NOT NULL REFERENCES pasien(id) ON DELETE CASCADE,
    dokter_id  INTEGER NOT NULL REFERENCES dokter(id) ON DELETE CASCADE,
    tanggal    TEXT NOT NULL,
    jam        TEXT NOT NULL,
    keluhan    TEXT,
    status     TEXT NOT NULL DEFAULT 'Menunggu'
               CHECK (status IN ('Menunggu','Dikonfirmasi','Selesai','Batal'))
);

-- Hasil pemeriksaan
CREATE TABLE rekam_medis (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    pasien_id  INTEGER NOT NULL REFERENCES pasien(id) ON DELETE CASCADE,
    dokter_id  INTEGER NOT NULL REFERENCES dokter(id) ON DELETE CASCADE,
    tanggal    TEXT NOT NULL,
    diagnosa   TEXT NOT NULL,
    tindakan   TEXT,
    resep      TEXT
);

CREATE INDEX idx_janji_tanggal ON janji(tanggal);
CREATE INDEX idx_rm_pasien ON rekam_medis(pasien_id);

-- ============================================================
-- DATA CONTOH (akun user dibuat oleh app.py agar password ter-hash)
-- ============================================================
INSERT INTO pasien (nama, nik, tgl_lahir, jenis_kelamin, alamat, telepon) VALUES
 ('Budi Santoso',  '3171010101900001', '1990-01-01', 'Laki-laki', 'Jl. Melati No. 5, Jakarta', '081234567801'),
 ('Siti Aminah',   '3171010202950002', '1995-02-02', 'Perempuan', 'Jl. Kenanga No. 12, Bogor', '081234567802'),
 ('Andi Wijaya',   '3171010303850003', '1985-03-03', 'Laki-laki', 'Jl. Mawar No. 8, Depok',    '081234567803'),
 ('Dewi Lestari',  '3171010404000004', '2000-04-04', 'Perempuan', 'Jl. Anggrek No. 3, Bekasi', '081234567804');

INSERT INTO dokter (nama, spesialis, telepon, jadwal_praktik) VALUES
 ('dr. Rina Kartika, Sp.PD', 'Penyakit Dalam', '081111111101', 'Senin - Rabu, 08.00 - 12.00'),
 ('dr. Hendra Gunawan',      'Umum',           '081111111102', 'Senin - Jumat, 13.00 - 17.00'),
 ('dr. Maya Putri, Sp.A',    'Anak',           '081111111103', 'Kamis - Sabtu, 09.00 - 13.00');

INSERT INTO obat (nama_obat, satuan, stok, harga) VALUES
 ('Paracetamol 500 mg', 'Strip',  120, 5000),
 ('Amoxicillin 500 mg', 'Strip',   80, 12000),
 ('Cetirizine 10 mg',   'Strip',   60, 8000),
 ('Vitamin C 500 mg',   'Botol',   45, 25000),
 ('Antasida Doen',      'Botol',   10, 9000);

INSERT INTO janji (pasien_id, dokter_id, tanggal, jam, keluhan, status) VALUES
 (1, 2, date('now'),         '13.30', 'Demam dan batuk 3 hari',  'Dikonfirmasi'),
 (2, 1, date('now'),         '09.00', 'Nyeri ulu hati',          'Menunggu'),
 (3, 3, date('now','+1 day'),'10.00', 'Kontrol anak',            'Menunggu'),
 (4, 2, date('now','-1 day'),'14.00', 'Alergi kulit',            'Selesai');

INSERT INTO rekam_medis (pasien_id, dokter_id, tanggal, diagnosa, tindakan, resep) VALUES
 (4, 2, date('now','-1 day'), 'Dermatitis alergi', 'Pemeriksaan fisik kulit', 'Cetirizine 10 mg 1x1 selama 5 hari');
