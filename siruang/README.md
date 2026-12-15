# SIRUANG — Reservasi Ruang Kampus dengan Persetujuan Pengelola

Project Akhir Pemrograman Berbasis Kerangka Kerja (Informatika, Universitas Bengkulu). Framework: **Django 5/6** (pola MTV, setara MVC), SQLite.

## Instalasi
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data        # kata sandi akun contoh dicetak sekali (atau set SEED_PASSWORD)
python manage.py runserver
```
Akun contoh: `mhs1`, `mhs2` (mahasiswa), `pengelola1` (pengelola). Rahasia tidak disimpan di repository: set `DJANGO_SECRET_KEY` untuk produksi.

## Pengujian
```bash
python manage.py test      # 12 tes otomatis (11 skenario + 1 tes layanan)
```

## Fitur
- 2 peran: mahasiswa (ajukan/batalkan miliknya) dan pengelola (setujui/tolak, CRUD ruang), otorisasi di sisi server (403).
- 4 entitas berelasi: User/Profile, Gedung, Ruang, Reservasi. CRUD: Ruang, Reservasi.
- **Kontribusi orisinal:** deteksi bentrok hanya terhadap reservasi *disetujui*, lalu **saran alternatif otomatis** (ruang lain berkapasitas cukup pada jam sama + 3 slot kosong terdekat di ruang yang sama). Persetujuan ganda yang bentrok dicegah ulang saat pengelola menyetujui.
- Validasi: jam, kapasitas, tanggal lampau; CSRF; penanganan 403/404.

## Dokumen
Lihat folder `docs/` (proposal, arsitektur & ERD, perbandingan desain, skenario uji, protokol uji pengguna, kerangka laporan, logbook, refleksi).

## Penggunaan AI generatif
Kerangka awal kode dan dokumen dibantu AI (Claude). Seluruh kode wajib diverifikasi, dijalankan, dan dipahami anggota kelompok sebelum demo. Catat penggunaan di logbook.
