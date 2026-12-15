import json
from datetime import date, time

from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import services
from .forms import KeputusanForm, ReservasiForm, RuangForm
from .models import Profile, Reservasi, Ruang


def is_pengelola(user):
    if not user.is_authenticated:
        return False
    p, _ = Profile.objects.get_or_create(user=user)
    return p.role == Profile.PENGELOLA


def pengelola_required(view):
    @login_required
    def wrapper(request, *a, **kw):
        if not is_pengelola(request.user):
            raise PermissionDenied  # otorisasi sisi server -> 403
        return view(request, *a, **kw)
    return wrapper


@login_required
def ruang_list(request):
    return render(request, 'reservasi/ruang_list.html', {'ruang': Ruang.objects.select_related('gedung'),
                                                          'pengelola': is_pengelola(request.user)})


@login_required
def reservasi_saya(request):
    return render(request, 'reservasi/saya.html', {'items': request.user.reservasi.select_related('ruang__gedung')})


@login_required
def reservasi_buat(request):
    form = ReservasiForm(request.POST or None, initial={'ruang': request.GET.get('ruang')})
    saran = None
    if request.method == 'POST' and form.is_valid():
        r = form.save(commit=False)
        r.pemohon = request.user
        try:
            r.full_clean(exclude=['pemohon'])
        except Exception as e:
            form.add_error(None, getattr(e, 'messages', [str(e)]))
        else:
            if services.bentrok(r.ruang, r.tanggal, r.jam_mulai, r.jam_selesai).exists():
                form.add_error(None, 'Jadwal bentrok dengan reservasi yang sudah disetujui.')
                saran = {'ruang': services.ruang_alternatif(r.ruang, r.tanggal, r.jam_mulai, r.jam_selesai, r.jumlah_peserta),
                         'slot': services.slot_alternatif(r.ruang, r.tanggal, r.jam_mulai, r.jam_selesai)}
            else:
                r.save()
                messages.success(request, 'Reservasi diajukan, menunggu persetujuan pengelola.')
                return redirect('reservasi_saya')
    kap = {r.pk: r.kapasitas for r in Ruang.objects.all()}
    return render(request, 'reservasi/reservasi_form.html', {'form': form, 'saran': saran, 'kapasitas': kap})


@login_required
@require_POST
def reservasi_batal(request, pk):
    r = get_object_or_404(Reservasi, pk=pk)
    if r.pemohon_id != request.user.id:
        raise PermissionDenied
    if r.status in (Reservasi.MENUNGGU, Reservasi.DISETUJUI):
        r.status = Reservasi.DIBATALKAN
        r.save()
        messages.success(request, 'Reservasi dibatalkan.')
    return redirect('reservasi_saya')


@pengelola_required
def antrian(request):
    return render(request, 'reservasi/antrian.html',
                  {'items': Reservasi.objects.filter(status=Reservasi.MENUNGGU).select_related('ruang__gedung', 'pemohon')})


@pengelola_required
@require_POST
def keputusan(request, pk, aksi):
    r = get_object_or_404(Reservasi, pk=pk)
    f = KeputusanForm(request.POST)
    catatan = f.cleaned_data['catatan'] if f.is_valid() else ''
    if r.status != Reservasi.MENUNGGU:
        messages.error(request, 'Hanya reservasi berstatus menunggu yang dapat diproses.')
    elif aksi == 'setujui':
        if services.bentrok(r.ruang, r.tanggal, r.jam_mulai, r.jam_selesai, exclude_pk=r.pk).exists():
            messages.error(request, 'Tidak bisa disetujui: bentrok dengan reservasi lain.')
        else:
            r.status, r.catatan_pengelola = Reservasi.DISETUJUI, catatan
            r.save()
            messages.success(request, 'Reservasi disetujui.')
    elif aksi == 'tolak':
        r.status, r.catatan_pengelola = Reservasi.DITOLAK, catatan
        r.save()
        messages.success(request, 'Reservasi ditolak.')
    else:
        raise PermissionDenied
    return redirect('antrian')


@pengelola_required
def ruang_form(request, pk=None):
    obj = get_object_or_404(Ruang, pk=pk) if pk else None
    form = RuangForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('ruang_list')
    return render(request, 'reservasi/form.html', {'form': form, 'judul': 'Ruang'})


@pengelola_required
@require_POST
def ruang_hapus(request, pk):
    get_object_or_404(Ruang, pk=pk).delete()
    return redirect('ruang_list')


@login_required
def api_cek(request):
    """Pemeriksaan ketersediaan langsung (dipakai JS saat form diisi)."""
    try:
        r = Ruang.objects.get(pk=int(request.GET.get('ruang', '')))
        tgl = date.fromisoformat(request.GET.get('tanggal', ''))
    except (ValueError, Ruang.DoesNotExist):
        return JsonResponse({'status': 'kosong'})
    sibuk = [{'mulai': x.jam_mulai.strftime('%H:%M'), 'selesai': x.jam_selesai.strftime('%H:%M')}
             for x in Reservasi.objects.filter(ruang=r, tanggal=tgl, status=Reservasi.DISETUJUI)]
    out = {'status': 'info', 'sibuk': sibuk, 'kapasitas': r.kapasitas}
    try:
        mulai = time.fromisoformat(request.GET.get('mulai', ''))
        selesai = time.fromisoformat(request.GET.get('selesai', ''))
    except ValueError:
        return JsonResponse(out)
    if selesai <= mulai:
        out.update(status='salah', pesan='Jam selesai harus setelah jam mulai.')
    elif services.bentrok(r, tgl, mulai, selesai).exists():
        try:
            peserta = int(request.GET.get('peserta') or 0)
        except ValueError:
            peserta = 0
        out.update(status='bentrok', pesan='Bentrok dengan reservasi yang sudah disetujui.',
                   ruang=[{'id': x.pk, 'nama': str(x), 'kapasitas': x.kapasitas}
                          for x in services.ruang_alternatif(r, tgl, mulai, selesai, peserta)],
                   slot=[{'mulai': a.strftime('%H:%M'), 'selesai': b.strftime('%H:%M')}
                         for a, b in services.slot_alternatif(r, tgl, mulai, selesai)])
    else:
        out.update(status='ok', pesan='Slot tersedia. Reservasi akan masuk antrian persetujuan.')
    return JsonResponse(out)
