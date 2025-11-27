import os
import django
import random
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edulearn.settings')
django.setup()

from core.models import CustomUser, Guru, Siswa, OrangTua, Kelas, Pengumuman, Aktivitas, OrangTuaSiswa

print("Menghapus data lama...")
Aktivitas.objects.all().delete()
Pengumuman.objects.all().delete()
OrangTuaSiswa.objects.all().delete()
Kelas.objects.all().delete()
OrangTua.objects.all().delete()
Siswa.objects.all().delete()
Guru.objects.all().delete()
CustomUser.objects.all().delete()

print("Membuat data dummy...")

print("Membuat data User Admin...")
admin_users = [
    {
        'username': 'admin',
        'email': 'admin@edulearn.com',
        'password': 'admin123',
        'user_type': 'admin',
        'first_name': 'System',
        'last_name': 'Administrator',
        'is_staff': True,
        'is_superuser': True,
        'is_active': True
    },
    {
        'username': 'kepsek',
        'email': 'kepsek@edulearn.com',
        'password': 'kepsek123',
        'user_type': 'admin',
        'first_name': 'Dr. Ahmad',
        'last_name': 'Wijaya, M.Pd',
        'is_staff': True,
        'is_superuser': False,
        'is_active': True
    },
    {
        'username': 'staff_tu',
        'email': 'tu@edulearn.com',
        'password': 'staff123',
        'user_type': 'admin',
        'first_name': 'Siti',
        'last_name': 'Rahmawati',
        'is_staff': True,
        'is_superuser': False,
        'is_active': True
    }
    {
        'username': 'innes',
        'email': 'innesluthfiani@students.unnes.ac.id',
        'password': 'feriska30#',
        'user_type': 'admin',
        'first_name': 'innes luthfiani',
        'last_name': 'feriska'
        'is_staff': True,
        'is_superuser': False,
        'is_active': True
    }
]

for user_data in admin_users:
    user = CustomUser.objects.create_user(
        username=user_data['username'],
        email=user_data['email'],
        password=user_data['password'],
        user_type=user_data['user_type'],
        first_name=user_data['first_name'],
        last_name=user_data['last_name'],
        is_staff=user_data['is_staff'],
        is_superuser=user_data['is_superuser'],
        is_active=user_data['is_active']
    )
    print(f"  ✓ {user_data['first_name']} {user_data['last_name']} ({user_data['username']})")

print("\n✅ DATA DUMMY BERHASIL DIBUAT!")
print(f"📊 Total Users: {CustomUser.objects.count()}")