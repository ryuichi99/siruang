from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Profile(models.Model):
    MAHASISWA, PENGELOLA = 'mahasiswa', 'pengelola'
    ROLES = [(MAHASISWA, 'Mahasiswa'), (PENGELOLA, 'Pengelola')]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLES, default=MAHASISWA)

    def __str__(self):
        return f'{self.user} ({self.role})'


class Gedung(models.Model):
    nama = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nama


class Ruang(models.Model):
    gedung = models.ForeignKey(Gedung, on_delete=models.CASCADE, related_name='ruang')
    nama = models.CharField(max_length=100)
    kapasitas = models.PositiveIntegerField()

    class Meta:
        unique_together = ('gedung', 'nama')
        ordering = ['gedung__nama', 'nama']

    def __str__(self):
        return f'{self.gedung} - {self.nama}'


class Reservasi(models.Model):
    MENUNGGU, DISETUJUI, DITOLAK, DIBATALKAN = 'menunggu', 'disetujui', 'ditolak', 'dibatalkan'
    STATUS = [(MENUNGGU, 'Menunggu'), (DISETUJUI, 'Disetujui'), (DITOLAK, 'Ditolak'), (DIBATALKAN, 'Dibatalkan')]
    pemohon = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reservasi')
    ruang = models.ForeignKey(Ruang, on_delete=models.CASCADE, related_name='reservasi')
    tanggal = models.DateField()
    jam_mulai = models.TimeField()
    jam_selesai = models.TimeField()
    keperluan = models.CharField(max_length=200)
    jumlah_peserta = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=STATUS, default=MENUNGGU)
    catatan_pengelola = models.CharField(max_length=200, blank=True)
    dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['tanggal', 'jam_mulai']
        verbose_name_plural = 'reservasi'

    def clean(self):
        if self.jam_mulai and self.jam_selesai and self.jam_selesai <= self.jam_mulai:
            raise ValidationError('Jam selesai harus setelah jam mulai.')
        if self.ruang_id and self.jumlah_peserta and self.jumlah_peserta > self.ruang.kapasitas:
            raise ValidationError(f'Jumlah peserta melebihi kapasitas ruang ({self.ruang.kapasitas}).')

    def __str__(self):
        return f'{self.ruang} {self.tanggal} {self.jam_mulai}-{self.jam_selesai}'
