# Proposal (1 halaman) — SIRUANG
**Anggota/NPM:** (isi) 

| Komponen | Isian |
|---|---|
| Masalah, pengguna, solusi saat ini | Reservasi ruang (lab/seminar/diskusi) dilakukan lewat chat atau kertas; pengelola sulit memeriksa bentrok, mahasiswa tidak tahu status. Pengguna: mahasiswa/organisasi dan pengelola ruang. |
| Asumsi awal & bukti dibutuhkan | A1: bentrok jadwal adalah masalah utama. A2: mahasiswa lebih lama memesan lewat chat daripada lewat form. A3: pengelola ingin persetujuan, bukan pemesanan otomatis. Bukti: wawancara singkat 2 orang (mahasiswa + pengelola) dan catatan jumlah bentrok/kesalahan. |
| Kebutuhan, alur utama, framework | Alur: ajukan -> cek bentrok -> menunggu -> setujui/tolak -> mahasiswa melihat status. Django (ORM, auth, migrasi, test runner bawaan). |
| Dua alternatif & pilihan awal | D1: pemesanan otomatis tanpa persetujuan. D2: pengajuan dengan persetujuan + bentrok hanya dari reservasi disetujui. Pilihan awal: D2 (lihat 03_perbandingan_desain.md). |
| Inovasi & ukuran efektivitas | Saran alternatif otomatis saat bentrok. Ukuran: tingkat keberhasilan tugas + jumlah langkah/waktu sebelum (manual/chat) vs sesudah (aplikasi). |
