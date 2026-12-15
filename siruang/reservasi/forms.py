from django import forms

from .models import Reservasi, Ruang


class RuangForm(forms.ModelForm):
    class Meta:
        model = Ruang
        fields = ['gedung', 'nama', 'kapasitas']

    def clean_kapasitas(self):
        k = self.cleaned_data['kapasitas']
        if k < 1:
            raise forms.ValidationError('Kapasitas minimal 1.')
        return k


class ReservasiForm(forms.ModelForm):
    class Meta:
        model = Reservasi
        fields = ['ruang', 'tanggal', 'jam_mulai', 'jam_selesai', 'keperluan', 'jumlah_peserta']
        widgets = {
            'tanggal': forms.DateInput(attrs={'type': 'date'}),
            'jam_mulai': forms.TimeInput(attrs={'type': 'time'}),
            'jam_selesai': forms.TimeInput(attrs={'type': 'time'}),
        }

    def clean_tanggal(self):
        from django.utils import timezone
        t = self.cleaned_data['tanggal']
        if t < timezone.localdate():
            raise forms.ValidationError('Tanggal tidak boleh di masa lalu.')
        return t


class KeputusanForm(forms.Form):
    catatan = forms.CharField(max_length=200, required=False)
