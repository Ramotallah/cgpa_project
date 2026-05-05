from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('gpa/', views.gpa_view, name='gpa'),
    path('delete/<int:id>/', views.delete_course, name='delete'),
    path('edit/<int:id>/', views.edit_course, name='edit'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('download-pdf/', views.download_pdf, name='download_pdf'),
]