"""
URL configuration for edulearn project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
"""
URL configuration for edulearn project.
"""
from django.contrib import admin
from django.urls import path
from core import views 

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('home/', views.index, name='home'),
    path('about/', views.about, name='about'),
    path('course/', views.course, name='course'),
    path('instructor', views.instructor, name='instructor'),
    path('instructor-details', views.instructor_detail, name='instructor_detail'),
    path('blog/', views.blog, name='blog'),
    path('blog-single/', views.blog_single, name='blog_single'),
    path('contact/', views.contact, name='contact'),

    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('reset-password/', views.reset_password, name='reset_password'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('users/', views.users, name='users'),
    path('users/add/', views.add_user, name='add_user'),
    path('users/edit/', views.edit_user, name='edit_user'),
    path('users/delete/', views.delete_user, name='delete_user'),
    path('users/detail/', views.get_user_detail, name='get_user_detail'),
    path('users/siswa-list/', views.get_siswa_list, name='get_siswa_list'),
    
    path('class/', views.kelas, name='class'),
    path('class/add/', views.add_kelas, name='add_kelas'),
    path('class/edit/', views.edit_kelas, name='edit_kelas'),
    path('class/delete/', views.delete_kelas, name='delete_kelas'),
    path('class/detail/', views.get_kelas_detail, name='get_kelas_detail'),
    path('class/guru-list/', views.get_guru_list, name='get_guru_list'),

    path('announcements/', views.pengumuman, name='pengumuman'),
    path('announcement/add/', views.add_pengumuman, name='add_pengumuman'),
    path('announcement/edit/', views.edit_pengumuman, name='edit_pengumuman'),
    path('announcement/delete/', views.delete_pengumuman, name='delete_pengumuman'),
    path('announcement/detail/', views.get_pengumuman_detail, name='get_pengumuman_detail'),
]