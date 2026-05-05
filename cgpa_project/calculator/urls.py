from django.urls import path
from . import views

urlpatterns = [

    # AUTH FLOW (MAIN ENTRY)

    path('', views.signup_view, name='home'),   # default landing page (signup)
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),


    # GPA SYSTEM (MAIN APP)

    path('gpa/', views.gpa_view, name='gpa'),


    # COURSE ACTIONS
    
    path('delete/<int:id>/', views.delete_course, name='delete_course'),
    path('edit/<int:id>/', views.edit_course, name='edit_course'),


    # REPORT + SESSION
    path('download/', views.download_pdf, name='download_pdf'),
    path('logout/', views.logout_view, name='logout'),
]