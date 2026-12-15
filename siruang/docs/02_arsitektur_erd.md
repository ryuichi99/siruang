# Arsitektur dan ERD
**Pola:** Django MTV (Model = `models.py`, Template = `templates/`, View = `views.py`), logika bisnis dipisah di `services.py`. Alasan Django: auth, ORM, migrasi, proteksi CSRF, dan test runner tersedia bawaan sehingga waktu 14 hari fokus pada desain.

```mermaid
erDiagram
    USER ||--|| PROFILE : memiliki
    USER ||--o{ RESERVASI : mengajukan
    GEDUNG ||--o{ RUANG : berisi
    RUANG ||--o{ RESERVASI : dipesan
    PROFILE { string role "mahasiswa|pengelola" }
    RUANG { string nama int kapasitas }
    RESERVASI { date tanggal time jam_mulai time jam_selesai string keperluan int jumlah_peserta string status string catatan_pengelola }
```

**Alur utama:** Mahasiswa mengisi form -> validasi form + `full_clean` -> `services.bentrok` -> (bentrok: tampilkan `ruang_alternatif` + `slot_alternatif`) / (aman: simpan status *menunggu*) -> pengelola membuka antrian -> setujui (dicek bentrok ulang) atau tolak -> status tampil di "Reservasi saya".

**Hak akses:** mahasiswa: lihat ruang, ajukan, batalkan miliknya. Pengelola: semua itu + antrian, setujui/tolak, CRUD ruang. Pengecekan peran di server (dekorator `pengelola_required`).
