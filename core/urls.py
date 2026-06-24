from django.contrib import admin
from django.urls import path, include 
from portal import views 

urlpatterns = [
    path('django-admin/', admin.site.urls),
    
    # Auth Paths
    path('', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboards Direct Mapping
    path('dashboard/', views.admin_dashboard_view, name='admin_dashboard'), 
    path('student-hub/', views.student_dashboard_view, name='student_dashboard'),

    # REST APIs include
    path('', include('portal.urls')), 
]