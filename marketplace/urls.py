from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('workers/', views.worker_list, name='worker_list'),
    path('workers/<int:pk>/', views.worker_detail, name='worker_detail'),
    path('signup/', views.sign_up, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='marketplace/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/edit/', views.edit_worker_profile, name='edit_worker_profile'),
    path('jobs/new/', views.create_job, name='create_job'),
    path('workers/<int:pk>/request/', views.request_worker, name='request_worker'),
    path('jobs/<int:pk>/status/', views.update_job_status, name='update_job_status'),
    path('jobs/<int:pk>/review/', views.create_review, name='create_review'),
]
