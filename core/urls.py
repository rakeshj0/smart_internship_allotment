from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Login/Logout
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Registration
    path('register/student/', views.register_student, name='register_student'),
    path('register/org/', views.register_org, name='register_org'),

    # Student
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/preferences/', views.student_preferences, name='student_preferences'),
    path('student/allocation/', views.view_allocation, name='view_allocation'),
    path('student/grievance/', views.raise_grievance, name='raise_grievance'),
    path('student/grievances/', views.student_grievances, name='student_grievances'),

    # Organization
    path('org/dashboard/', views.org_dashboard, name='org_dashboard'),

    # Admin Allocation Run
    path('admin/run-allocation/', views.run_allocation_view, name='run_allocation'),
]
