# Skenario Uji (semua otomatis di `reservasi/tests.py`, 12 tes lulus)
| ID | Jenis | Skenario | Hasil diharapkan |
|---|---|---|---|
| S1 | Normal | Mahasiswa mengajukan reservasi valid | Tersimpan, status menunggu |
| S2 | Tidak valid | Jam selesai <= jam mulai | Ditolak, tidak tersimpan |
| S3 | Tidak valid | Peserta > kapasitas | Ditolak |
| S4 | Tidak valid | Tanggal lampau | Ditolak |
| S5 | Tanpa izin | Mahasiswa buka antrian pengelola | 403 |
| S6 | Tanpa izin | Belum login | Redirect ke login |
| S7 | Tanpa izin | Batalkan reservasi milik orang lain | 403 |
| S8 | Batas | Slot menempel (selesai = mulai berikutnya) | Tidak dianggap bentrok |
| S9 | Bentrok | Tumpang tindih dengan reservasi disetujui | Ditolak + saran ruang & slot |
| S10 | Batas | Dua pengajuan tumpang tindih, keduanya disetujui | Yang kedua gagal disetujui |
| S11 | Otorisasi | Hapus ruang oleh mahasiswa vs pengelola | 403 vs berhasil |
| T12 | Unit | Slot alternatif terdekat | 11:00-12:00 untuk permintaan 10:00-11:00 |
