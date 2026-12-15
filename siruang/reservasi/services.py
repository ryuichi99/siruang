"""Kontribusi orisinal: deteksi bentrok + saran alternatif otomatis.

Hanya reservasi berstatus DISETUJUI yang memblokir jadwal. Saat bentrok,
sistem menyarankan (a) ruang lain berkapasitas cukup pada jam yang sama,
(b) slot kosong terdekat di ruang yang sama.
"""
from datetime import datetime, timedelta, time

from .models import Reservasi, Ruang

JAM_BUKA, JAM_TUTUP = time(7, 0), time(21, 0)


def bentrok(ruang, tanggal, mulai, selesai, exclude_pk=None):
    qs = Reservasi.objects.filter(ruang=ruang, tanggal=tanggal, status=Reservasi.DISETUJUI,
                                  jam_mulai__lt=selesai, jam_selesai__gt=mulai)
    if exclude_pk:
        qs = qs.exclude(pk=exclude_pk)
    return qs


def ruang_alternatif(ruang, tanggal, mulai, selesai, peserta):
    kandidat = Ruang.objects.filter(kapasitas__gte=peserta).exclude(pk=ruang.pk)
    return [r for r in kandidat if not bentrok(r, tanggal, mulai, selesai).exists()]


def slot_alternatif(ruang, tanggal, mulai, selesai, maks=3):
    """Cari slot berdurasi sama pada hari itu, langkah 30 menit, terdekat dari jam diminta."""
    durasi = datetime.combine(tanggal, selesai) - datetime.combine(tanggal, mulai)
    awal = datetime.combine(tanggal, JAM_BUKA)
    akhir = datetime.combine(tanggal, JAM_TUTUP)
    diminta = datetime.combine(tanggal, mulai)
    hasil, t = [], awal
    while t + durasi <= akhir:
        if t != diminta and not bentrok(ruang, tanggal, t.time(), (t + durasi).time()).exists():
            hasil.append((abs((t - diminta).total_seconds()), t.time(), (t + durasi).time()))
        t += timedelta(minutes=30)
    hasil.sort()
    return [(a, b) for _, a, b in hasil[:maks]]
