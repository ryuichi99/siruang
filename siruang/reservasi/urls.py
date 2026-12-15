from django.urls import path

from . import views

urlpatterns = [
    path('', views.ruang_list, name='ruang_list'),
    path('ruang/baru/', views.ruang_form, name='ruang_baru'),
    path('ruang/<int:pk>/ubah/', views.ruang_form, name='ruang_ubah'),
    path('ruang/<int:pk>/hapus/', views.ruang_hapus, name='ruang_hapus'),
    path('reservasi/baru/', views.reservasi_buat, name='reservasi_baru'),
    path('reservasi/saya/', views.reservasi_saya, name='reservasi_saya'),
    path('reservasi/<int:pk>/batal/', views.reservasi_batal, name='reservasi_batal'),
    path('api/cek/', views.api_cek, name='api_cek'),
    path('antrian/', views.antrian, name='antrian'),
    path('antrian/<int:pk>/<str:aksi>/', views.keputusan, name='keputusan'),
]
