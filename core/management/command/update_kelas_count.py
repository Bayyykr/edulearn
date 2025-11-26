from django.core.management.base import BaseCommand
from django.db import transaction
from core.models import Kelas, Siswa 

class Command(BaseCommand):
    help = 'Update jumlah siswa untuk semua kelas berdasarkan data siswa yang aktif'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Tampilkan detail setiap kelas',
        )
    
    def handle(self, *args, **options):
        verbose = options['verbose']
        
        self.stdout.write('🔄 Memulai update jumlah siswa untuk semua kelas...')
        
        semua_kelas = Kelas.objects.all()
        total_kelas = semua_kelas.count()
        
        if total_kelas == 0:
            self.stdout.write(
                self.style.WARNING('⚠️ Tidak ada kelas yang ditemukan di database')
            )
            return
        
        self.stdout.write(f'📚 Ditemukan {total_kelas} kelas di database')
        
        updated_count = 0
        dengan_perubahan = 0
        
        with transaction.atomic():
            for kelas in semua_kelas:
                jumlah_siswa_aktif = Siswa.objects.filter(
                    kelas=kelas.nama_kelas,
                    status='aktif'
                ).count()
                
                jumlah_lama = kelas.jumlah_siswa
                
                if jumlah_lama != jumlah_siswa_aktif:
                    kelas.jumlah_siswa = jumlah_siswa_aktif
                    kelas.save(update_fields=['jumlah_siswa'])
                    dengan_perubahan += 1
                    
                    if verbose:
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'✅ {kelas.nama_kelas}: {jumlah_lama} → {jumlah_siswa_aktif} siswa'
                            )
                        )
                else:
                    if verbose:
                        self.stdout.write(
                            f'   {kelas.nama_kelas}: {jumlah_siswa_aktif} siswa (tidak berubah)'
                        )
                
                updated_count += 1
            
            progress = (updated_count / total_kelas) * 100
            self.stdout.write(f'📊 Progress: {updated_count}/{total_kelas} kelas ({progress:.1f}%)')
        
        self.stdout.write('\n' + '='*50)
        self.stdout.write(
            self.style.SUCCESS(
                f'🎉 Berhasil update {updated_count} kelas!'
            )
        )
        
        if dengan_perubahan > 0:
            self.stdout.write(
                self.style.WARNING(
                    f'📈 {dengan_perubahan} kelas mengalami perubahan data'
                )
            )
        else:
            self.stdout.write('ℹ️ Semua data sudah up-to-date')
        
        total_siswa_aktif = Siswa.objects.filter(status='aktif').count()
        total_kapasitas = sum(kelas.kapasitas for kelas in semua_kelas)
        persentase_terisi = (total_siswa_aktif / total_kapasitas * 100) if total_kapasitas > 0 else 0
        
        self.stdout.write(f'👥 Total siswa aktif: {total_siswa_aktif}')
        self.stdout.write(f'🏫 Total kapasitas: {total_kapasitas}')
        self.stdout.write(f'📊 Persentase terisi: {persentase_terisi:.1f}%')