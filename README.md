# SIRUANG — Sistem Reservasi Ruang Kampus

SIRUANG adalah aplikasi web berbasis Django untuk mengelola peminjaman ruang kampus. Mahasiswa dapat melihat daftar ruang, mengajukan reservasi, dan memantau statusnya. Pengelola memproses pengajuan melalui antrian persetujuan dan mengelola data ruang.

Fitur pembeda: saat jadwal bentrok, sistem tidak hanya menolak, tetapi **langsung menyarankan alternatif** berupa ruang lain yang kosong dan slot waktu terdekat di ruang yang sama.

## Fitur

**Mahasiswa**
- Melihat daftar ruang beserta kapasitas, dengan pencarian dan filter kapasitas.
- Mengajukan reservasi (ruang, tanggal, jam mulai/selesai, keperluan, jumlah peserta).
- Pemeriksaan ketersediaan langsung saat mengisi form (tanpa reload), lengkap dengan saran alternatif.
- Melihat riwayat "Reservasi saya" dengan filter status, serta membatalkan reservasi sendiri.

**Pengelola**
- Antrian persetujuan: menyetujui atau menolak reservasi dengan catatan opsional.
- CRUD ruang (tambah, ubah, hapus).
- Persetujuan dicek ulang di server, sehingga dua reservasi bentrok tidak bisa sama-sama disetujui.

**Umum**
- Login/logout, otorisasi berbasis peran (mahasiswa / pengelola) di sisi server.
- Tema terang/gelap (tersimpan di browser).
- Antarmuka berbahasa Indonesia, zona waktu `Asia/Jakarta`.

## Aturan Bisnis

- Hanya reservasi berstatus **Disetujui** yang memblokir jadwal.
- Slot bersebelahan (jam selesai = jam mulai berikutnya) **tidak** dianggap bentrok.
- Jam selesai harus setelah jam mulai.
- Jumlah peserta tidak boleh melebihi kapasitas ruang.
- Tanggal reservasi tidak boleh di masa lalu.
- Jam operasional untuk pencarian slot alternatif: **07.00–21.00**, dengan langkah 30 menit.
- Alur status: `Menunggu` → `Disetujui` / `Ditolak`; pemohon dapat mengubah `Menunggu` atau `Disetujui` menjadi `Dibatalkan`.

## Teknologi

- Python 3 dan Django (`Django>=5.2`)
- SQLite (basis data bawaan)
- HTML template Django, CSS, dan JavaScript murni (tanpa framework frontend)

## Struktur Proyek

```
siruang/
├── config/                 # Konfigurasi proyek (settings, urls, wsgi, asgi)
├── reservasi/              # Aplikasi utama
│   ├── models.py           # Profile, Gedung, Ruang, Reservasi
│   ├── views.py            # Logika halaman dan endpoint API
│   ├── services.py         # Deteksi bentrok + saran alternatif
│   ├── forms.py            # Validasi form
│   ├── urls.py             # Routing
│   ├── context.py          # Context processor peran pengguna
│   ├── admin.py            # Registrasi Django Admin
│   ├── tests.py            # Tes otomatis (11 skenario + tes layanan/tampilan)
│   ├── management/commands/seed_data.py   # Data contoh
│   ├── templates/          # Template HTML
│   └── static/reservasi/   # app.css dan app.js
├── manage.py
└── requirements.txt
```

## Instalasi

Prasyarat: Python 3.10+ dan `pip`.

```bash
# 1. Masuk ke folder proyek
cd siruang

# 2. Buat dan aktifkan virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Pasang dependensi
pip install -r requirements.txt

# 4. Buat tabel basis data
python manage.py migrate

# 5. (Opsional) Isi data contoh
python manage.py seed_data

# 6. Jalankan server
python manage.py runserver
```

Buka `http://127.0.0.1:8000/` lalu login.

## Data Contoh

Perintah `seed_data` membuat data sintetis:

| Akun         | Peran     |
|--------------|-----------|
| `mhs1`       | Mahasiswa |
| `mhs2`       | Mahasiswa |
| `pengelola1` | Pengelola |

Selain akun, dibuat satu gedung (**Gedung Teknik**) dengan tiga ruang: Lab Komputer 1 (30), Ruang Seminar (80), dan R. Diskusi A (10).

Kata sandi akun contoh diambil dari variabel lingkungan `SEED_PASSWORD`. Jika tidak diset, kata sandi acak dibuat dan **dicetak sekali** di terminal, jadi catat saat perintah dijalankan.

```bash
SEED_PASSWORD=rahasia-saya python manage.py seed_data
```

Untuk membuat akun admin Django (akses `/admin/`):

```bash
python manage.py createsuperuser
```

## Konfigurasi

Dibaca dari variabel lingkungan:

| Variabel            | Fungsi                                              | Default                          |
|---------------------|-----------------------------------------------------|----------------------------------|
| `DJANGO_SECRET_KEY` | Secret key Django                                   | Acak setiap server dijalankan    |
| `DJANGO_DEBUG`      | `1` untuk mode debug, selain itu nonaktif           | `1`                              |
| `SEED_PASSWORD`     | Kata sandi akun contoh pada `seed_data`             | Acak (dicetak sekali)            |

> **Catatan:** jika `DJANGO_SECRET_KEY` tidak diset, kunci baru dibuat tiap server restart sehingga sesi login lama menjadi tidak valid. Untuk penggunaan lebih dari sekadar percobaan lokal, set variabel ini secara tetap.

## Peran Pengguna

Peran disimpan di model `Profile`. Pengguna baru otomatis menjadi **mahasiswa**. Untuk menjadikan seseorang pengelola, ubah `role` pada Profile-nya lewat Django Admin (`/admin/` → Profiles).

## Daftar Endpoint

| URL                              | Akses     | Keterangan                              |
|----------------------------------|-----------|-----------------------------------------|
| `/`                              | Login     | Daftar ruang                            |
| `/reservasi/baru/`               | Login     | Form pengajuan reservasi                |
| `/reservasi/saya/`               | Login     | Riwayat reservasi milik sendiri         |
| `/reservasi/<id>/batal/`         | Pemilik   | Membatalkan reservasi (POST)            |
| `/api/cek/`                      | Login     | Cek ketersediaan + saran alternatif (JSON) |
| `/antrian/`                      | Pengelola | Antrian persetujuan                     |
| `/antrian/<id>/setujui\|tolak/`  | Pengelola | Memutuskan reservasi (POST)             |
| `/ruang/baru/`, `/ruang/<id>/ubah/`, `/ruang/<id>/hapus/` | Pengelola | CRUD ruang |
| `/akun/login/`, `/akun/logout/`  | —         | Autentikasi                             |
| `/admin/`                        | Superuser | Django Admin                            |

Contoh pemanggilan `/api/cek/`:

```
GET /api/cek/?ruang=1&tanggal=2026-12-20&mulai=10:00&selesai=12:00&peserta=10
```

Nilai `status` pada respons: `kosong`, `info`, `salah`, `bentrok`, atau `ok`. Saat `bentrok`, respons memuat daftar `ruang` dan `slot` alternatif.

## Menjalankan Tes

```bash
python manage.py test
```

Tes mencakup skenario: pengajuan normal, input tidak valid (jam terbalik, melebihi kapasitas, tanggal lampau), akses tanpa login atau tanpa izin, kasus batas slot bersebelahan, bentrok beserta saran alternatif, pencegahan persetujuan ganda yang bentrok, dan otorisasi CRUD ruang.

## Catatan Penggunaan di Server

Konfigurasi bawaan ditujukan untuk pengembangan lokal. Sebelum dipasang di server publik:

- Set `DJANGO_DEBUG=0` dan `DJANGO_SECRET_KEY` yang tetap.
- Isi `ALLOWED_HOSTS` di `config/settings.py` (saat ini kosong).
- Jalankan `python manage.py collectstatic` dan sajikan berkas statis lewat web server.
- Pertimbangkan basis data selain SQLite untuk beban banyak pengguna.
