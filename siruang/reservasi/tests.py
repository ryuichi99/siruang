from datetime import date, time, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from . import services
from .models import Gedung, Profile, Reservasi, Ruang


class Base(TestCase):
    def setUp(self):
        self.mhs = User.objects.create_user('mhs', password='x-test-1')
        self.mhs2 = User.objects.create_user('mhs2', password='x-test-1')
        self.adm = User.objects.create_user('adm', password='x-test-1')
        Profile.objects.create(user=self.mhs)
        Profile.objects.create(user=self.mhs2)
        Profile.objects.create(user=self.adm, role=Profile.PENGELOLA)
        g = Gedung.objects.create(nama='G')
        self.r1 = Ruang.objects.create(gedung=g, nama='A', kapasitas=20)
        self.r2 = Ruang.objects.create(gedung=g, nama='B', kapasitas=30)
        self.besok = date.today() + timedelta(days=1)

    def data(self, **kw):
        d = dict(ruang=self.r1.pk, tanggal=self.besok, jam_mulai='09:00', jam_selesai='11:00',
                 keperluan='Rapat', jumlah_peserta=10)
        d.update(kw)
        return d

    def setuju(self, **kw):
        p = dict(pemohon=self.mhs2, ruang=self.r1, tanggal=self.besok, jam_mulai=time(9), jam_selesai=time(11),
                 keperluan='x', jumlah_peserta=5, status=Reservasi.DISETUJUI)
        p.update(kw)
        return Reservasi.objects.create(**p)


class Skenario(Base):
    # S1 normal
    def test_s1_ajukan_normal(self):
        self.client.force_login(self.mhs)
        r = self.client.post(reverse('reservasi_baru'), self.data())
        self.assertRedirects(r, reverse('reservasi_saya'))
        self.assertEqual(Reservasi.objects.get().status, Reservasi.MENUNGGU)

    # S2 input tidak valid: jam terbalik
    def test_s2_jam_terbalik(self):
        self.client.force_login(self.mhs)
        self.client.post(reverse('reservasi_baru'), self.data(jam_mulai='11:00', jam_selesai='09:00'))
        self.assertEqual(Reservasi.objects.count(), 0)

    # S3 input tidak valid: melebihi kapasitas
    def test_s3_kapasitas(self):
        self.client.force_login(self.mhs)
        self.client.post(reverse('reservasi_baru'), self.data(jumlah_peserta=21))
        self.assertEqual(Reservasi.objects.count(), 0)

    # S4 input tidak valid: tanggal lampau
    def test_s4_tanggal_lampau(self):
        self.client.force_login(self.mhs)
        self.client.post(reverse('reservasi_baru'), self.data(tanggal=date.today() - timedelta(days=1)))
        self.assertEqual(Reservasi.objects.count(), 0)

    # S5 akses tanpa izin: mahasiswa membuka antrian pengelola
    def test_s5_mahasiswa_ditolak_antrian(self):
        self.client.force_login(self.mhs)
        self.assertEqual(self.client.get(reverse('antrian')).status_code, 403)

    # S6 akses tanpa login
    def test_s6_tanpa_login_redirect(self):
        r = self.client.get(reverse('reservasi_saya'))
        self.assertEqual(r.status_code, 302)
        self.assertIn('login', r.url)

    # S7 akses tanpa izin: mahasiswa tidak bisa membatalkan milik orang lain
    def test_s7_batal_milik_orang_lain(self):
        rv = self.setuju(status=Reservasi.MENUNGGU)
        self.client.force_login(self.mhs)
        self.assertEqual(self.client.post(reverse('reservasi_batal', args=[rv.pk])).status_code, 403)

    # S8 kasus batas: slot bersebelahan (selesai = mulai) tidak bentrok
    def test_s8_bersebelahan_tidak_bentrok(self):
        self.setuju()
        self.client.force_login(self.mhs)
        self.client.post(reverse('reservasi_baru'), self.data(jam_mulai='11:00', jam_selesai='12:00'))
        self.assertEqual(Reservasi.objects.filter(status=Reservasi.MENUNGGU).count(), 1)

    # S9 bentrok + saran alternatif (kontribusi orisinal)
    def test_s9_bentrok_ada_saran(self):
        self.setuju()
        self.client.force_login(self.mhs)
        r = self.client.post(reverse('reservasi_baru'), self.data(jam_mulai='10:00', jam_selesai='12:00'))
        self.assertEqual(Reservasi.objects.filter(status=Reservasi.MENUNGGU).count(), 0)
        self.assertIn(self.r2, r.context['saran']['ruang'])
        self.assertTrue(r.context['saran']['slot'])

    # S10 pengelola menyetujui; persetujuan kedua yang bentrok ditolak sistem
    def test_s10_persetujuan_bentrok_dicegah(self):
        a = self.setuju(status=Reservasi.MENUNGGU)
        b = self.setuju(status=Reservasi.MENUNGGU, jam_mulai=time(10), jam_selesai=time(12))
        self.client.force_login(self.adm)
        self.client.post(reverse('keputusan', args=[a.pk, 'setujui']))
        self.client.post(reverse('keputusan', args=[b.pk, 'setujui']))
        a.refresh_from_db(); b.refresh_from_db()
        self.assertEqual((a.status, b.status), (Reservasi.DISETUJUI, Reservasi.MENUNGGU))

    # S11 CRUD ruang hanya pengelola
    def test_s11_crud_ruang_otorisasi(self):
        self.client.force_login(self.mhs)
        self.assertEqual(self.client.post(reverse('ruang_hapus', args=[self.r1.pk])).status_code, 403)
        self.client.force_login(self.adm)
        self.client.post(reverse('ruang_hapus', args=[self.r1.pk]))
        self.assertFalse(Ruang.objects.filter(pk=self.r1.pk).exists())


class Layanan(Base):
    def test_slot_alternatif_terdekat(self):
        self.setuju()
        slot = services.slot_alternatif(self.r1, self.besok, time(10), time(11))
        self.assertTrue(all(not services.bentrok(self.r1, self.besok, a, b).exists() for a, b in slot))
        self.assertEqual(slot[0], (time(11), time(12)))


class Tampilan(Base):
    def test_halaman_dapat_dibuka(self):
        self.client.force_login(self.mhs)
        for n in ('ruang_list', 'reservasi_baru', 'reservasi_saya'):
            self.assertEqual(self.client.get(reverse(n)).status_code, 200, n)

    def test_menu_antrian_hanya_untuk_pengelola(self):
        self.client.force_login(self.mhs)
        self.assertNotContains(self.client.get(reverse('ruang_list')), reverse('antrian'))
        self.client.force_login(self.adm)
        self.assertContains(self.client.get(reverse('ruang_list')), reverse('antrian'))

    def test_api_cek_bentrok_dan_saran(self):
        self.setuju()
        self.client.force_login(self.mhs)
        d = self.client.get(reverse('api_cek'), dict(ruang=self.r1.pk, tanggal=self.besok, mulai='10:00', selesai='12:00', peserta=10)).json()
        self.assertEqual(d['status'], 'bentrok')
        self.assertEqual(d['sibuk'], [{'mulai': '09:00', 'selesai': '11:00'}])
        self.assertTrue(d['slot'] and any(r['id'] == self.r2.pk for r in d['ruang']))
        ok = self.client.get(reverse('api_cek'), dict(ruang=self.r1.pk, tanggal=self.besok, mulai='13:00', selesai='14:00')).json()
        self.assertEqual(ok['status'], 'ok')

    def test_api_cek_perlu_login(self):
        self.assertEqual(self.client.get(reverse('api_cek')).status_code, 302)
