from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.models import AbstractUser, Group, Permission

class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (
        ('admin', 'Admin'),
        ('guru', 'Guru'),
        ('siswa', 'Siswa'),
        ('orangtua', 'Orang Tua'),
    )
    
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='siswa')
    phone = models.CharField(max_length=15, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    groups = models.ManyToManyField(
        Group,
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='customuser_set',  
        related_query_name='customuser',
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='customuser_set',  
        related_query_name='customuser',
    )
    
    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"

    class Meta:
        db_table = 'custom_user'


class Guru(models.Model):
    STATUS_CHOICES = [
        ('aktif', 'Aktif'),
        ('nonaktif', 'Nonaktif'),
    ]
    
    nip = models.CharField(max_length=20, primary_key=True)
    nama = models.CharField(max_length=100)
    email = models.EmailField()
    mata_pelajaran = models.CharField(max_length=100)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='aktif')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def get_nama_depan(self):
        if self.nama:
            return self.nama.split()[0]
        return "Unknown"

    
    def __str__(self):
        return f"{self.nama} ({self.nip})"

    class Meta:
        db_table = 'guru'
        verbose_name_plural = 'Guru'

class Siswa(models.Model):
    STATUS_CHOICES = [
        ('aktif', 'Aktif'),
        ('nonaktif', 'Nonaktif'),
    ]
    
    nisn = models.CharField(max_length=10, primary_key=True)
    nama = models.CharField(max_length=100)
    email = models.EmailField()
    kelas = models.CharField(max_length=20)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='aktif')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def get_nama_depan(self):
        if self.nama:
            return self.nama.split()[0]
        return "Unknown"
    
    def __str__(self):
        return f"{self.nama}"

    class Meta:
        db_table = 'siswa'

class OrangTua(models.Model):
    STATUS_CHOICES = [
        ('aktif', 'Aktif'),
        ('nonaktif', 'Nonaktif'),
    ]
    
    id_orangtua = models.CharField(max_length=10, primary_key=True)
    nama = models.CharField(max_length=100)
    email = models.EmailField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='aktif')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def get_nama_depan(self):
        if self.nama:
            return self.nama.split()[0]
        return "Unknown"
    
    def get_nama_siswa(self):
        siswa_list = self.orangtuasiswa_set.all()
        if siswa_list:
            nama_siswa = []
            for relasi in siswa_list:
                nama_depan = relasi.siswa.get_nama_depan()
                nama_siswa.append(f"{nama_depan} ({relasi.siswa.nisn})")
            return ", ".join(nama_siswa)
        return "-"
    
    def get_siswa_ids(self):
        return list(self.orangtuasiswa_set.values_list('siswa__nisn', flat=True))
    
    def get_jumlah_siswa(self):
        return self.orangtuasiswa_set.count()

    def __str__(self):
        return f"{self.nama}"

    class Meta:
        db_table = 'orang_tua'

class OrangTuaSiswa(models.Model):
    orangtua = models.ForeignKey(OrangTua, on_delete=models.CASCADE)
    siswa = models.ForeignKey(Siswa, on_delete=models.CASCADE)
    
    class Meta:
        db_table = 'orangtua_siswa'
        unique_together = ['orangtua', 'siswa']

class Kelas(models.Model):
    STATUS_CHOICES = [
        ('aktif', 'Aktif'),
        ('nonaktif', 'Nonaktif'),
    ]
    
    id = models.AutoField(primary_key=True)
    nama_kelas = models.CharField(max_length=20)
    deskripsi = models.CharField(max_length=100)
    guru = models.ForeignKey(Guru, on_delete=models.CASCADE)
    jumlah_siswa = models.IntegerField(default=0)
    kapasitas = models.IntegerField()
    tahun_ajaran = models.CharField(max_length=9)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='aktif')
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    
    def update_jumlah_siswa(self):
        count = Siswa.objects.filter(
            kelas=self.nama_kelas, 
            status='aktif'
        ).count()
        self.jumlah_siswa = count
        self.save()
        return count
    
    def get_siswa_list(self):
        return Siswa.objects.filter(kelas=self.nama_kelas, status='aktif')
    
    def __str__(self):
        return self.nama_kelas
    class Meta:
        db_table = 'kelas'
        verbose_name_plural = 'Kelas'
        ordering = ['-id']  

from django.conf import settings

class Pengumuman(models.Model):
    id = models.AutoField(primary_key=True)
    STATUS_CHOICES = [
        ('aktif', 'Aktif'),
        ('nonaktif', 'Nonaktif'),
    ]

    TARGET_CHOICES = [
        ('semua', 'Semua Pengguna'),
        ('siswa', 'Semua Siswa'),
        ('guru', 'Semua Guru'),
    ]
    
    judul = models.CharField(max_length=200)
    tanggal = models.DateField()
    target = models.CharField(max_length=10, choices=TARGET_CHOICES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='aktif')
    dilihat = models.IntegerField(default=0)
    konten = models.TextField()
    dibuat_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='pengumuman_dibuat'
    )
    dibuat_pada = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.judul

    class Meta:
        db_table = 'pengumuman'
        ordering = ['-tanggal', '-dibuat_pada']

class Aktivitas(models.Model):
    TIPE_AKTIVITAS = [
        ('kelas_baru', 'Kelas Baru Ditambahkan'),
        ('siswa_baru', 'Siswa Baru Terdaftar'),
        ('pengumuman', 'Pengumuman Dikirim'),
        ('guru_baru', 'Guru Ditambahkan'),
    ]
    
    tipe = models.CharField(max_length=20, choices=TIPE_AKTIVITAS)
    deskripsi = models.CharField(max_length=200)
    waktu = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.deskripsi

    class Meta:
        db_table = 'aktivitas'