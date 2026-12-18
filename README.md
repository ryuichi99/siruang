# SIRUANG, Sistem Reservasi Ruang Kampus

SIRUANG adalah aplikasi web berbasis Django untuk mengelola peminjaman ruang kampus. Mahasiswa dapat melihat daftar ruang, mengajukan reservasi, dan memantau statusnya. Pengelola memproses pengajuan melalui antrian persetujuan dan mengelola data ruang.

Fitur pembeda: saat jadwal bentrok, sistem tidak hanya menolak, tetapi **langsung menyarankan alternatif** berupa ruang lain yang kosong dan slot waktu terdekat di ruang yang sama.

## Anggota Kelompok

| Nama Lengkap | NPM | Peran Utama |
|--------------|-----|-------------|
| Ahmad Febriyan | G1A024005 | Backend & Data |
| Muhammad Fikran Al Farizi | G1A024025 | Frontend & Integrasi |
| Yudhistira Rizky Ramadhan | G1A024079 | QA & Pengembangan |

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

