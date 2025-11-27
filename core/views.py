from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from .models import Guru, Siswa, OrangTua, Kelas, Pengumuman, Aktivitas, OrangTuaSiswa, CustomUser
from django.db import models 
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from .decorators import admin_required
from django.views.decorators.http import require_POST
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
import json

def index(request):
    return render(request, 'index.html')
def about(request):
    return render(request, 'about.html')
def course(request):
    return render(request, 'course.html')
def instructor(request):
    return render(request, 'instructor.html')
def instructor_detail(request):
    return render(request, 'instructor-details.html')
def blog(request):
    return render(request, 'blog.html')
def blog_single(request):
    return render(request, 'blog-single.html')
def contact(request):
    return render(request, 'contact.html')

def login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email = data.get('email', '').strip()
            password = data.get('password', '').strip()
            
            print(f"Login attempt - Email: {email}")
            
            if not email or not password:
                return JsonResponse({
                    'success': False,
                    'message': 'Email dan password harus diisi'
                }, status=400)
            
            try:
                user = CustomUser.objects.get(email=email)
                print(f"User found: {user.username}, Active: {user.is_active}")
            except CustomUser.DoesNotExist:
                print("User not found")
                return JsonResponse({
                    'success': False,
                    'message': 'Email atau password salah'
                }, status=400)
            
            user = authenticate(request, username=user.username, password=password)
            
            if user is not None:
                if user.is_active:
                    auth_login(request, user)
                    print(f"Login successful for user: {user.username}")
            
                    Aktivitas.objects.create(
                        tipe='login',
                        deskripsi=f'User {user.username} berhasil login'
                    )
                    
                    return JsonResponse({
                        'success': True,
                        'message': 'Login berhasil!',
                        'redirect_url': '/dashboard/'
                    })
                else:
                    print("User account is inactive")
                    return JsonResponse({
                        'success': False,
                        'message': 'Akun Anda tidak aktif'
                    }, status=400)
            else:
                print("Authentication failed - invalid password")
                return JsonResponse({
                    'success': False,
                    'message': 'Email atau password salah'
                }, status=400)
                
        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'message': 'Format data tidak valid'
            }, status=400)
        except Exception as e:
            print(f"Login error: {str(e)}")
            import traceback
            traceback.print_exc()
            return JsonResponse({
                'success': False,
                'message': f'Terjadi kesalahan sistem: {str(e)}'
            }, status=500)
    
    return render(request, 'auth/login.html')

def logout(request):
    if request.user.is_authenticated:
        Aktivitas.objects.create(
            tipe='logout',
            deskripsi=f'User {request.user.username} logout'
        )
        auth_logout(request)
    
    return redirect('login')

@admin_required
def dashboard(request):
    total_guru = Guru.objects.count()
    total_siswa = Siswa.objects.count()
    total_orangtua = OrangTua.objects.count()
    total_kelas = Kelas.objects.count()
    
    total_siswa_aktif = Siswa.objects.filter(status='aktif').count()
    total_guru_aktif = Guru.objects.filter(status='aktif').count()
    total_orangtua_aktif = OrangTua.objects.filter(status='aktif').count()
    total_kelas_aktif = Kelas.objects.filter(status='aktif').count()
    
    persentase_siswa_aktif = round((total_siswa_aktif / total_siswa * 100) if total_siswa > 0 else 0)
    persentase_guru_aktif = round((total_guru_aktif / total_guru * 100) if total_guru > 0 else 0)
    persentase_orangtua_aktif = round((total_orangtua_aktif / total_orangtua * 100) if total_orangtua > 0 else 0)
    
    aktivitas_terbaru = Aktivitas.objects.all().order_by('-waktu')[:3]
    
    bulan_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun']
    siswa_data = [12, 19, 15, 22, 18, total_siswa]
    
    distribusi_siswa_per_kelas = get_distribusi_siswa_per_kelas()
    
    context = {
        'total_guru': total_guru,
        'total_siswa': total_siswa,
        'total_orangtua': total_orangtua,
        'total_kelas': total_kelas,
        'total_siswa_aktif': total_siswa_aktif,
        'total_guru_aktif': total_guru_aktif,
        'total_orangtua_aktif': total_orangtua_aktif,
        'total_kelas_aktif': total_kelas_aktif,
        'persentase_siswa_aktif': persentase_siswa_aktif,
        'persentase_guru_aktif': persentase_guru_aktif,
        'persentase_orangtua_aktif': persentase_orangtua_aktif,
        'aktivitas_terbaru': aktivitas_terbaru,
        'bulan_labels': bulan_labels,
        'siswa_data': siswa_data,
        'distribusi_siswa_per_kelas': distribusi_siswa_per_kelas,
    }
    return render(request, 'admin/dashboard.html', context)

def get_distribusi_siswa_per_kelas():
    try:
        kelas_aktif = Kelas.objects.filter(status='aktif').order_by('nama_kelas')
        
        labels = []
        data = []
        background_colors = [
            '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', 
            '#9966FF', '#FF9F40', '#FF6384', '#C9CBCF'
        ]
        
        for i, kelas in enumerate(kelas_aktif):
            labels.append(kelas.nama_kelas)
            data.append(kelas.jumlah_siswa)
        
        if not labels:
            labels = ['Belum Ada Kelas']
            data = [0]
            background_colors = ['#C9CBCF']
        
        return {
            'labels': labels,
            'data': data,
            'background_colors': background_colors[:len(labels)]
        }
        
    except Exception as e:
        print(f"Error getting distribusi siswa: {e}")
        return {
            'labels': ['Error'],
            'data': [0],
            'background_colors': ['#FF6384']
        }

@admin_required
def users(request):
    active_tab = request.GET.get('tab', 'guru')
    
    guru_list = Guru.objects.all().order_by('nip')
    siswa_list = Siswa.objects.all().order_by('nisn')
    orangtua_list = OrangTua.objects.prefetch_related('orangtuasiswa_set__siswa').all().order_by('id_orangtua')
    semua_siswa = Siswa.objects.all()
    
    daftar_kelas = Kelas.objects.filter(status='aktif').order_by('nama_kelas')

    page = request.GET.get('page', 1)
    
    guru_paginator = Paginator(guru_list, 5)
    guru_page_obj = guru_paginator.get_page(page)
    
    siswa_paginator = Paginator(siswa_list, 5)
    siswa_page_obj = siswa_paginator.get_page(page)
    
    orangtua_paginator = Paginator(orangtua_list, 5)
    orangtua_page_obj = orangtua_paginator.get_page(page)

    context = {
        'guru_list': guru_page_obj,
        'siswa_list': siswa_page_obj,
        'orangtua_list': orangtua_page_obj,
        'semua_siswa': semua_siswa,
        'daftar_kelas': daftar_kelas,
        'active_tab': active_tab,
    }
    return render(request, 'admin/users.html', context)
    
@csrf_exempt
@require_http_methods(["POST"])
def add_user(request):
    try:
        data = json.loads(request.body)
        user_type = data.get('type')
        
        if user_type == 'guru':
            nip = data.get('nip', '').strip()
            if not nip:
                last_guru = Guru.objects.all().order_by('-created_at').first()
                if last_guru and last_guru.nip.startswith('G'):
                    last_num = int(last_guru.nip[1:]) + 1
                else:
                    last_num = 1
                nip = f"G{str(last_num).zfill(3)}"
            
            mata_pelajaran = data.get('mata_pelajaran') or data.get('mapel', 'Umum')
            
            guru = Guru.objects.create(
                nip=nip,
                nama=data.get('nama'),
                email=data.get('email'),
                mata_pelajaran=mata_pelajaran,
                status=data.get('status', 'aktif')
            )
            
            Aktivitas.objects.create(
                tipe='guru_baru',
                deskripsi=f'Guru baru ditambahkan: {guru.nama}'
            )
            
            return JsonResponse({
                'success': True, 
                'message': 'Guru berhasil ditambahkan',
                'data': {
                    'nip': guru.nip,
                    'nama': guru.nama
                }
            })
            
        elif user_type == 'siswa':
            nisn = data.get('nisn', '').strip()
            if not nisn:
                last_siswa = Siswa.objects.all().order_by('-created_at').first()
                if last_siswa and last_siswa.nisn.startswith('S'):
                    last_num = int(last_siswa.nisn[1:]) + 1
                else:
                    last_num = 1
                nisn = f"S{str(last_num).zfill(3)}"
            
            kelas_value = data.get('kelas')
            if not kelas_value:
                first_kelas = Kelas.objects.filter(status='aktif').first()
                kelas_value = first_kelas.nama_kelas if first_kelas else 'Belum Ada Kelas'
            
            siswa = Siswa.objects.create(
                nisn=nisn,
                nama=data.get('nama'),
                email=data.get('email'),
                kelas=kelas_value,
                status=data.get('status', 'aktif')
            )
            
            Aktivitas.objects.create(
                tipe='siswa_baru',
                deskripsi=f'Siswa baru terdaftar: {siswa.nama}'
            )
            
            return JsonResponse({
                'success': True, 
                'message': 'Siswa berhasil ditambahkan',
                'data': {
                    'nisn': siswa.nisn,
                    'nama': siswa.nama
                }
            })
            
        elif user_type == 'orangtua':
            id_orangtua = data.get('id_orangtua', '').strip()
            if not id_orangtua:
                last_orangtua = OrangTua.objects.all().order_by('-created_at').first()
                if last_orangtua and last_orangtua.id_orangtua.startswith('O'):
                    last_num = int(last_orangtua.id_orangtua[1:]) + 1
                else:
                    last_num = 1
                id_orangtua = f"O{str(last_num).zfill(3)}"
            
            orangtua = OrangTua.objects.create(
                id_orangtua=id_orangtua,
                nama=data.get('nama'),
                email=data.get('email'),
                status=data.get('status', 'aktif')
            )
            
            siswa_ids = data.get('siswa_ids', [])
            added_count = 0
            for siswa_id in siswa_ids:
                try:
                    siswa = Siswa.objects.get(nisn=siswa_id)
                    OrangTuaSiswa.objects.create(orangtua=orangtua, siswa=siswa)
                    added_count += 1
                except Siswa.DoesNotExist:
                    continue
            
            Aktivitas.objects.create(
                tipe='guru_baru',
                deskripsi=f'Orang tua baru ditambahkan: {orangtua.nama} ({added_count} siswa)'
            )
            
            return JsonResponse({
                'success': True, 
                'message': f'Orang tua berhasil ditambahkan dengan {added_count} siswa',
                'data': {
                    'id_orangtua': orangtua.id_orangtua,
                    'nama': orangtua.nama
                }
            })
        
        else:
            return JsonResponse({
                'success': False, 
                'message': 'Tipe user tidak valid'
            }, status=400)
            
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def edit_user(request):
    try:
        data = json.loads(request.body)
        user_type = data.get('type')
        user_id = data.get('id')
        
        print(f"Received data: {data}")
        
        if user_type == 'guru':
            guru = get_object_or_404(Guru, nip=user_id)
            guru.nama = data.get('nama', guru.nama)
            guru.email = data.get('email', guru.email)
            
            mata_pelajaran = data.get('mata_pelajaran') or data.get('mapel')
            if mata_pelajaran:
                guru.mata_pelajaran = mata_pelajaran
            
            if 'status' in data:
                guru.status = data.get('status')
                print(f"Updating guru status to: {guru.status}")
            
            guru.save()
            
            return JsonResponse({
                'success': True, 
                'message': 'Data guru berhasil diperbarui',
                'status': guru.status
            })
            
        elif user_type == 'siswa':
            siswa = get_object_or_404(Siswa, nisn=user_id)
            
            old_kelas = siswa.kelas
            old_status = siswa.status
            
            siswa.nama = data.get('nama', siswa.nama)
            siswa.email = data.get('email', siswa.email)
            siswa.kelas = data.get('kelas', siswa.kelas)
            
            if 'status' in data:
                siswa.status = data.get('status')
                print(f"Updating siswa status to: {siswa.status}")
            
            siswa.save()
            
            update_kelas_counts(old_kelas, siswa.kelas, old_status, siswa.status)
            
            return JsonResponse({
                'success': True, 
                'message': 'Data siswa berhasil diperbarui',
                'status': siswa.status
            })
            
        elif user_type == 'orangtua':
            orangtua = get_object_or_404(OrangTua, id_orangtua=user_id)
            orangtua.nama = data.get('nama', orangtua.nama)
            orangtua.email = data.get('email', orangtua.email)
            
            if 'status' in data:
                orangtua.status = data.get('status')
                print(f"Updating orangtua status to: {orangtua.status}")
            
            orangtua.save()
            
            if 'siswa_ids' in data:
                OrangTuaSiswa.objects.filter(orangtua=orangtua).delete()
                siswa_ids = data.get('siswa_ids', [])
                for siswa_id in siswa_ids:
                    try:
                        siswa = Siswa.objects.get(nisn=siswa_id)
                        OrangTuaSiswa.objects.create(orangtua=orangtua, siswa=siswa)
                    except Siswa.DoesNotExist:
                        continue
            
            return JsonResponse({
                'success': True, 
                'message': 'Data orang tua berhasil diperbarui',
                'status': orangtua.status
            })
        
        else:
            return JsonResponse({
                'success': False, 
                'message': 'Tipe user tidak valid'
            }, status=400)
            
    except Exception as e:
        print(f"Error in edit_user: {str(e)}")
        import traceback
        traceback.print_exc()
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=400)

def update_kelas_counts(old_kelas, new_kelas, old_status, new_status):
    try:
        if old_kelas and old_kelas != new_kelas:
            try:
                kelas_lama = Kelas.objects.get(nama_kelas=old_kelas)
                kelas_lama.update_jumlah_siswa()
                print(f"Updated kelas lama: {old_kelas}")
            except Kelas.DoesNotExist:
                print(f"Kelas lama tidak ditemukan: {old_kelas}")
        
        if new_kelas:
            try:
                kelas_baru = Kelas.objects.get(nama_kelas=new_kelas)
                kelas_baru.update_jumlah_siswa()
                print(f"Updated kelas baru: {new_kelas}")
            except Kelas.DoesNotExist:
                print(f"Kelas baru tidak ditemukan: {new_kelas}")
        
        if old_status == 'aktif' and new_status == 'nonaktif' and old_kelas:
            try:
                kelas_lama = Kelas.objects.get(nama_kelas=old_kelas)
                kelas_lama.update_jumlah_siswa()
                print(f"Updated kelas karena status change: {old_kelas}")
            except Kelas.DoesNotExist:
                print(f"Kelas untuk status change tidak ditemukan: {old_kelas}")
                
    except Exception as e:
        print(f"Error updating kelas counts: {e}")

@csrf_exempt
@require_http_methods(["POST"])
def delete_user(request):
    try:
        data = json.loads(request.body)
        user_type = data.get('type')
        user_id = data.get('id')
        
        if user_type == 'guru':
            guru = get_object_or_404(Guru, nip=user_id)
            nama = guru.nama
            guru.delete()
            Aktivitas.objects.create(
                tipe='guru_baru',
                deskripsi=f'Guru dihapus: {nama}'
            )
            return JsonResponse({
                'success': True, 
                'message': 'Guru berhasil dihapus'
            })
            
        elif user_type == 'siswa':
            siswa = get_object_or_404(Siswa, nisn=user_id)
            nama = siswa.nama
            siswa.delete()
            Aktivitas.objects.create(
                tipe='siswa_baru',
                deskripsi=f'Siswa dihapus: {nama}'
            )
            return JsonResponse({
                'success': True, 
                'message': 'Siswa berhasil dihapus'
            })
            
        elif user_type == 'orangtua':
            orangtua = get_object_or_404(OrangTua, id_orangtua=user_id)
            nama = orangtua.nama
            orangtua.delete()
            Aktivitas.objects.create(
                tipe='guru_baru',
                deskripsi=f'Orang tua dihapus: {nama}'
            )
            return JsonResponse({
                'success': True, 
                'message': 'Orang tua berhasil dihapus'
            })
            
        else:
            return JsonResponse({
                'success': False, 
                'message': 'Tipe user tidak valid'
            }, status=400)
            
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=400)

def get_user_detail(request):
    user_type = request.GET.get('type')
    user_id = request.GET.get('id')
    
    try:
        if user_type == 'guru':
            guru = get_object_or_404(Guru, nip=user_id)
            data = {
                'nip': guru.nip,
                'nama': guru.nama,
                'email': guru.email,
                'mata_pelajaran': guru.mata_pelajaran,
                'status': guru.status
            }
            
        elif user_type == 'siswa':
            siswa = get_object_or_404(Siswa, nisn=user_id)
            data = {
                'nisn': siswa.nisn,
                'nama': siswa.nama,
                'email': siswa.email,
                'kelas': siswa.kelas,
                'status': siswa.status
            }
            
        elif user_type == 'orangtua':
            orangtua = get_object_or_404(
                OrangTua.objects.prefetch_related('orangtuasiswa_set__siswa'), 
                id_orangtua=user_id
            )
            data = {
                'id_orangtua': orangtua.id_orangtua,
                'nama': orangtua.nama,
                'email': orangtua.email,
                'status': orangtua.status,
                'siswa_ids': orangtua.get_siswa_ids() 
            }
            
        else:
            return JsonResponse({
                'success': False, 
                'message': 'Tipe user tidak valid'
            }, status=400)
            
        return JsonResponse({
            'success': True, 
            'data': data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=400)

def get_siswa_list(request):
    try:
        siswa_list = Siswa.objects.filter(status='aktif').values('nisn', 'nama', 'kelas')
        return JsonResponse({
            'success': True, 
            'data': list(siswa_list)
        })
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=400)

@admin_required
def kelas(request):
    status_filter = request.GET.get('status', 'semua')
    search_query = request.GET.get('search', '')  
    
    kelas_list = Kelas.objects.all()
    for kelas in kelas_list:
        kelas.update_jumlah_siswa()
    
    kelas_data = Kelas.objects.select_related('guru').all().order_by('-id')
    
    if status_filter == 'aktif':
        kelas_data = kelas_data.filter(status='aktif')
    elif status_filter == 'nonaktif':
        kelas_data = kelas_data.filter(status='nonaktif')
    
    if search_query:
        kelas_data = kelas_data.filter(
            models.Q(nama_kelas__icontains=search_query) |
            models.Q(guru__nama__icontains=search_query) |
            models.Q(deskripsi__icontains=search_query) |
            models.Q(tahun_ajaran__icontains=search_query) |
            models.Q(guru__nip__icontains=search_query)
        )
    
    guru_aktif = Guru.objects.filter(status='aktif').order_by('nama')
    
    page = request.GET.get('page', 1)
    paginator = Paginator(kelas_data, 5)
    
    try:
        kelas_page = paginator.page(page)
    except PageNotAnInteger:
        kelas_page = paginator.page(1)
    except EmptyPage:
        kelas_page = paginator.page(paginator.num_pages)
    
    context = {
        'kelas_data': kelas_page,
        'guru_aktif': guru_aktif,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    return render(request, 'admin/class.html', context)

@csrf_exempt
@require_http_methods(["POST"])
def add_kelas(request):
    try:
        print("=" * 70)
        print("🚀 ADD KELAS - Request received")
        print(f"Method: {request.method}")
        print(f"Content-Type: {request.content_type}")
        print(f"POST data: {dict(request.POST)}")
        print("=" * 70)
        
        nama_kelas = request.POST.get('nama_kelas', '').strip()
        deskripsi = request.POST.get('deskripsi', '').strip()
        guru_id = request.POST.get('guru_id', '').strip()
        kapasitas = request.POST.get('kapasitas', '')
        tahun_ajaran = request.POST.get('tahun_ajaran', '').strip()
        
        if not nama_kelas:
            return JsonResponse({
                'success': False, 
                'message': 'Nama kelas harus diisi'
            }, status=400)
            
        if not deskripsi:
            return JsonResponse({
                'success': False, 
                'message': 'Deskripsi harus diisi'
            }, status=400)
            
        if not guru_id:
            return JsonResponse({
                'success': False, 
                'message': 'Wali kelas harus dipilih'
            }, status=400)
            
        if not kapasitas:
            return JsonResponse({
                'success': False, 
                'message': 'Kapasitas harus diisi'
            }, status=400)
            
        if not tahun_ajaran:
            return JsonResponse({
                'success': False, 
                'message': 'Tahun ajaran harus diisi'
            }, status=400)
        
        try:
            kapasitas_int = int(kapasitas)
            if kapasitas_int < 1 or kapasitas_int > 50:
                return JsonResponse({
                    'success': False, 
                    'message': 'Kapasitas harus antara 1-50'
                }, status=400)
        except (ValueError, TypeError):
            return JsonResponse({
                'success': False, 
                'message': 'Kapasitas harus berupa angka'
            }, status=400)
        
        try:
            guru = Guru.objects.get(nip=guru_id)
            print(f"✓ Guru ditemukan: {guru.nama}")
        except Guru.DoesNotExist:
            return JsonResponse({
                'success': False, 
                'message': f'Guru dengan NIP {guru_id} tidak ditemukan'
            }, status=400)
        
        if Kelas.objects.filter(nama_kelas=nama_kelas, tahun_ajaran=tahun_ajaran).exists():
            return JsonResponse({
                'success': False, 
                'message': f'Kelas {nama_kelas} untuk tahun ajaran {tahun_ajaran} sudah ada'
            }, status=400)
        
        kelas = Kelas.objects.create(
            nama_kelas=nama_kelas,
            deskripsi=deskripsi,
            guru=guru,
            kapasitas=kapasitas_int,
            tahun_ajaran=tahun_ajaran,
            status='aktif',
            jumlah_siswa=0
        )
        
        Aktivitas.objects.create(
            tipe='kelas_baru',
            deskripsi=f'Kelas baru dibuat: {kelas.nama_kelas} ({kelas.tahun_ajaran})'
        )
        
        return JsonResponse({
            'success': True, 
            'message': f'Kelas {kelas.nama_kelas} berhasil dibuat!',
            'data': {
                'id': kelas.id,
                'nama_kelas': kelas.nama_kelas,
                'deskripsi': kelas.deskripsi,
                'wali_kelas': kelas.guru.nama,
                'jumlah_siswa': kelas.jumlah_siswa,
                'kapasitas': kelas.kapasitas,
                'tahun_ajaran': kelas.tahun_ajaran,
                'status': kelas.status
            }
        })
        
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan server: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def edit_kelas(request):
    try:
        data = json.loads(request.body)
        
        kelas_id = data.get('id')
        nama_kelas = data.get('nama_kelas', '').strip()
        deskripsi = data.get('deskripsi', '').strip()
        guru_id = data.get('guru_id', '').strip()
        kapasitas = data.get('kapasitas', '')
        tahun_ajaran = data.get('tahun_ajaran', '').strip()
        status = data.get('status', 'aktif')
        
        if not all([kelas_id, nama_kelas, deskripsi, guru_id, kapasitas, tahun_ajaran]):
            return JsonResponse({
                'success': False, 
                'message': 'Semua field harus diisi'
            }, status=400)
        
        kelas = get_object_or_404(Kelas, id=kelas_id)
        
        try:
            kapasitas_int = int(kapasitas)
            if kapasitas_int < kelas.jumlah_siswa:
                return JsonResponse({
                    'success': False, 
                    'message': f'Kapasitas tidak boleh kurang dari jumlah siswa saat ini ({kelas.jumlah_siswa})'
                }, status=400)
        except (ValueError, TypeError):
            return JsonResponse({
                'success': False, 
                'message': 'Kapasitas harus berupa angka'
            }, status=400)
        
        try:
            guru = Guru.objects.get(nip=guru_id)
        except Guru.DoesNotExist:
            return JsonResponse({
                'success': False, 
                'message': 'Guru tidak ditemukan'
            }, status=400)
        
        if Kelas.objects.filter(
            nama_kelas=nama_kelas, 
            tahun_ajaran=tahun_ajaran
        ).exclude(id=kelas_id).exists():
            return JsonResponse({
                'success': False, 
                'message': 'Kelas dengan nama dan tahun ajaran yang sama sudah ada'
            }, status=400)
        
        kelas.nama_kelas = nama_kelas
        kelas.deskripsi = deskripsi
        kelas.guru = guru
        kelas.kapasitas = kapasitas_int
        kelas.tahun_ajaran = tahun_ajaran
        kelas.status = status
        kelas.save()
        
        return JsonResponse({
            'success': True, 
            'message': f'Kelas {kelas.nama_kelas} berhasil diperbarui',
            'data': {
                'id': kelas.id,
                'nama_kelas': kelas.nama_kelas,
                'status': kelas.status
            }
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False, 
            'message': 'Format data tidak valid'
        }, status=400)
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def delete_kelas(request):
    try:
        data = json.loads(request.body)
        kelas_id = data.get('id')
        
        if not kelas_id:
            return JsonResponse({
                'success': False, 
                'message': 'ID kelas tidak ditemukan'
            }, status=400)
        
        kelas = get_object_or_404(Kelas, id=kelas_id)
        nama_kelas = kelas.nama_kelas
        
        siswa_count = Siswa.objects.filter(
            kelas=kelas.nama_kelas, 
            status='aktif'
        ).count()
        
        if siswa_count > 0:
            return JsonResponse({
                'success': False, 
                'message': f'Tidak dapat menghapus kelas. Masih ada {siswa_count} siswa aktif di kelas ini.'
            }, status=400)
        
        kelas.delete()

        Aktivitas.objects.create(
            tipe='kelas_baru',
            deskripsi=f'Kelas dihapus: {nama_kelas}'
        )
        
        return JsonResponse({
            'success': True, 
            'message': f'Kelas {nama_kelas} berhasil dihapus'
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False, 
            'message': 'Format data tidak valid'
        }, status=400)
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=500)

def get_kelas_detail(request):
    try:
        kelas_id = request.GET.get('id')
        
        if not kelas_id:
            return JsonResponse({
                'success': False, 
                'message': 'ID kelas tidak ditemukan'
            }, status=400)
        
        kelas = get_object_or_404(Kelas, id=kelas_id)
        
        data = {
            'id': kelas.id,
            'nama_kelas': kelas.nama_kelas,
            'deskripsi': kelas.deskripsi,
            'guru_id': kelas.guru.nip,
            'guru_nama': kelas.guru.nama,
            'kapasitas': kelas.kapasitas,
            'tahun_ajaran': kelas.tahun_ajaran,
            'status': kelas.status,
            'jumlah_siswa': kelas.jumlah_siswa
        }
        
        return JsonResponse({
            'success': True, 
            'data': data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=400)

def get_guru_list(request):
    try:
        guru_list = Guru.objects.filter(status='aktif').values('nip', 'nama')
        return JsonResponse({
            'success': True, 
            'data': list(guru_list)
        })
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=400)

@admin_required
def pengumuman(request):
    search = request.GET.get('search', '')
    status_filter = request.GET.get('status', 'semua')
    
    pengumuman_data = Pengumuman.objects.select_related('dibuat_oleh').all().order_by('-tanggal', '-dibuat_pada')
    
    if search:
        pengumuman_data = pengumuman_data.filter(
            models.Q(judul__icontains=search) |
            models.Q(konten__icontains=search) |
            models.Q(dibuat_oleh__username__icontains=search)
        )
    
    if status_filter == 'aktif':
        pengumuman_data = pengumuman_data.filter(status='aktif')
    elif status_filter == 'nonaktif':
        pengumuman_data = pengumuman_data.filter(status='nonaktif')
    
    paginator = Paginator(pengumuman_data, 5)
    page = request.GET.get('page')
    
    try:
        pengumuman_page = paginator.page(page)
    except PageNotAnInteger:
        pengumuman_page = paginator.page(1)
    except EmptyPage:
        pengumuman_page = paginator.page(paginator.num_pages)
    
    context = {
        'pengumuman_data': pengumuman_page,
        'search_query': search,
        'status_filter': status_filter,
    } 
    return render(request, 'admin/announcements.html', context)

@csrf_exempt
@require_http_methods(["POST"])
def add_pengumuman(request):
    try:
        if not request.user.is_authenticated:
            print("🔍 DEBUG: User NOT authenticated")
            return JsonResponse({
                'success': False, 
                'message': 'Anda harus login untuk membuat pengumuman'
            }, status=401)
        
        try:
            user = CustomUser.objects.get(id=request.user.id)
            print(f"🔍 DEBUG: Valid CustomUser found: {user.username} (ID: {user.id})")
        except CustomUser.DoesNotExist:
            print("🔍 DEBUG: CustomUser not found for current user")
            return JsonResponse({
                'success': False, 
                'message': 'User tidak valid'
            }, status=400)
        
        judul = request.POST.get('judul', '').strip()
        tanggal_str = request.POST.get('tanggal', '').strip()  
        target = request.POST.get('target', '').strip()
        konten = request.POST.get('konten', '').strip()
        status = request.POST.get('status', 'aktif')
        
        print(f"🔍 DEBUG: Form data - Judul: {judul}, Tanggal: {tanggal_str}, Target: {target}")
        
        if not judul:
            return JsonResponse({
                'success': False, 
                'message': 'Judul pengumuman harus diisi'
            }, status=400)
        
        if not tanggal_str:
            return JsonResponse({
                'success': False, 
                'message': 'Tanggal harus diisi'
            }, status=400)
        
        if not target:
            return JsonResponse({
                'success': False, 
                'message': 'Target penerima harus dipilih'
            }, status=400)
        
        if not konten:
            return JsonResponse({
                'success': False, 
                'message': 'Konten pengumuman harus diisi'
            }, status=400)
        
        if target not in ['semua', 'siswa', 'guru']:
            return JsonResponse({
                'success': False, 
                'message': 'Target penerima tidak valid'
            }, status=400)
        
        try:
            from datetime import datetime
            tanggal = datetime.strptime(tanggal_str, '%Y-%m-%d').date()
        except ValueError:
            return JsonResponse({
                'success': False, 
                'message': 'Format tanggal tidak valid. Gunakan format YYYY-MM-DD'
            }, status=400)
        
        pengumuman = Pengumuman.objects.create(
            judul=judul,
            tanggal=tanggal,  
            target=target,
            konten=konten,
            status=status,
            dibuat_oleh=user,  
            dilihat=0
        )
        
        Aktivitas.objects.create(
            tipe='pengumuman',
            deskripsi=f'Pengumuman baru dibuat: {pengumuman.judul} oleh {user.username}'
        )
        
        return JsonResponse({
            'success': True, 
            'message': f'Pengumuman "{pengumuman.judul}" berhasil disimpan!',
            'data': {
                'id': pengumuman.id,
                'judul': pengumuman.judul,
                'tanggal': pengumuman.tanggal.strftime('%Y-%m-%d'),
                'target': pengumuman.target,
                'status': pengumuman.status
            }
        })
        
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan server: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def edit_pengumuman(request):
    try:
        data = json.loads(request.body)
        
        pengumuman_id = data.get('id')
        judul = data.get('judul', '').strip()
        tanggal = data.get('tanggal', '').strip()
        target = data.get('target', '').strip()
        konten = data.get('konten', '').strip()
        status = data.get('status', 'aktif')
        
        if not all([pengumuman_id, judul, tanggal, target, konten]):
            return JsonResponse({
                'success': False, 
                'message': 'Semua field harus diisi'
            }, status=400)
        
        pengumuman = get_object_or_404(Pengumuman, id=pengumuman_id)
        
        if target not in ['semua', 'siswa', 'guru']:
            return JsonResponse({
                'success': False, 
                'message': 'Target penerima tidak valid'
            }, status=400)
        
        pengumuman.judul = judul
        pengumuman.tanggal = tanggal
        pengumuman.target = target
        pengumuman.konten = konten
        pengumuman.status = status
        pengumuman.save()
        
        return JsonResponse({
            'success': True, 
            'message': f'Pengumuman "{pengumuman.judul}" berhasil diperbarui',
            'data': {
                'id': pengumuman.id,
                'judul': pengumuman.judul,
                'status': pengumuman.status
            }
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False, 
            'message': 'Format data tidak valid'
        }, status=400)
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def delete_pengumuman(request):
    try:
        data = json.loads(request.body)
        pengumuman_id = data.get('id')
        
        if not pengumuman_id:
            return JsonResponse({
                'success': False, 
                'message': 'ID pengumuman tidak ditemukan'
            }, status=400)
        
        pengumuman = get_object_or_404(Pengumuman, id=pengumuman_id)
        judul = pengumuman.judul
        
        pengumuman.delete()
        Aktivitas.objects.create(
            tipe='pengumuman',
            deskripsi=f'Pengumuman dihapus: {judul}'
        )
        
        return JsonResponse({
            'success': True, 
            'message': f'Pengumuman "{judul}" berhasil dihapus'
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False, 
            'message': 'Format data tidak valid'
        }, status=400)
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=500)

def get_pengumuman_detail(request):
    try:
        pengumuman_id = request.GET.get('id')
        
        if not pengumuman_id:
            return JsonResponse({
                'success': False, 
                'message': 'ID pengumuman tidak ditemukan'
            }, status=400)
        
        pengumuman = get_object_or_404(
            Pengumuman.objects.select_related('dibuat_oleh'), 
            id=pengumuman_id
        )
        
        is_preview = request.GET.get('preview', 'false').lower() == 'true'
        if is_preview:
            pengumuman.dilihat += 1
            pengumuman.save()
        
        data = {
            'id': pengumuman.id,
            'judul': pengumuman.judul,
            'tanggal': pengumuman.tanggal.strftime('%Y-%m-%d'),
            'target': pengumuman.target,
            'konten': pengumuman.konten,
            'status': pengumuman.status,
            'dilihat': pengumuman.dilihat,
            'dibuat_oleh': pengumuman.dibuat_oleh.username if pengumuman.dibuat_oleh else 'Admin',
            'dibuat_pada': pengumuman.dibuat_pada.strftime('%Y-%m-%d')
        }
        
        return JsonResponse({
            'success': True, 
            'data': data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'Terjadi kesalahan: {str(e)}'
        }, status=400)

CustomUser = get_user_model()

@csrf_exempt
@require_POST
def reset_password(request):
    try:
        data = json.loads(request.body)
        email = data.get('email')
        new_password = data.get('new_password')
        confirm_new_password = data.get('confirm_new_password')
        
        if not email or not new_password or not confirm_new_password:
            return JsonResponse({'success': False, 'message': 'Semua field harus diisi'})
        
        if new_password != confirm_new_password:
            return JsonResponse({'success': False, 'message': 'Password tidak cocok'})
        
        if len(new_password) < 6:
            return JsonResponse({'success': False, 'message': 'Password minimal 6 karakter'})
        
        try:
            user = CustomUser.objects.get(email=email)
            user.set_password(new_password)
            user.save()
            return JsonResponse({'success': True, 'message': 'Password berhasil direset'})
        except CustomUser.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Email tidak ditemukan'})
            
    except Exception as e:
        return JsonResponse({'success': False, 'message': 'Terjadi kesalahan sistem'})