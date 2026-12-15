import os
import secrets

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from reservasi.models import Gedung, Profile, Ruang


class Command(BaseCommand):
    help = 'Data contoh sintetis. Kata sandi dari env SEED_PASSWORD atau acak (dicetak sekali).'

    def handle(self, *a, **kw):
        pw = os.environ.get('SEED_PASSWORD') or secrets.token_urlsafe(8)
        for username, role in [('mhs1', 'mahasiswa'), ('mhs2', 'mahasiswa'), ('pengelola1', 'pengelola')]:
            u, created = User.objects.get_or_create(username=username)
            if created:
                u.set_password(pw)
                u.save()
            Profile.objects.update_or_create(user=u, defaults={'role': role})
        g, _ = Gedung.objects.get_or_create(nama='Gedung Teknik')
        for nama, kap in [('Lab Komputer 1', 30), ('Ruang Seminar', 80), ('R. Diskusi A', 10)]:
            Ruang.objects.get_or_create(gedung=g, nama=nama, defaults={'kapasitas': kap})
        self.stdout.write(f'Seed selesai. Kata sandi akun contoh (mhs1, mhs2, pengelola1): {pw}')
