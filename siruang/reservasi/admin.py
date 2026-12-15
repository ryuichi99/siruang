from django.contrib import admin
from .models import Gedung, Profile, Reservasi, Ruang
for m in (Gedung, Profile, Reservasi, Ruang):
    admin.site.register(m)
