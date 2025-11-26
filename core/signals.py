from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Siswa, Kelas

@receiver(post_save, sender=Siswa)
def update_kelas_on_siswa_save(sender, instance, **kwargs):
    try:
        if instance.pk:
            try:
                old_siswa = Siswa.objects.get(pk=instance.pk)
                if old_siswa.kelas != instance.kelas:
                    try:
                        kelas_lama = Kelas.objects.get(nama_kelas=old_siswa.kelas)
                        kelas_lama.update_jumlah_siswa()
                    except Kelas.DoesNotExist:
                        pass
            except Siswa.DoesNotExist:
                pass
        
        if instance.kelas and instance.status == 'aktif':
            try:
                kelas_baru = Kelas.objects.get(nama_kelas=instance.kelas)
                kelas_baru.update_jumlah_siswa()
            except Kelas.DoesNotExist:
                pass
                
    except Exception as e:
        print(f"Error updating kelas count: {e}")

@receiver(post_delete, sender=Siswa)
def update_kelas_on_siswa_delete(sender, instance, **kwargs):
    try:
        if instance.kelas:
            try:
                kelas = Kelas.objects.get(nama_kelas=instance.kelas)
                kelas.update_jumlah_siswa()
            except Kelas.DoesNotExist:
                pass
    except Exception as e:
        print(f"Error updating kelas count on delete: {e}")