from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter
from .views import StudentViewSet, CourseViewSet, DepartmentViewSet

# REST Framework ka automatic router jo URLs khud banata hai
router = DefaultRouter()

# 🔥 FIX: Teeno routers ko explicit unique 'basename' de diya taake error hamesha ke liye khatam ho jaye
router.register(r'students', StudentViewSet, basename='api-students')
router.register(r'courses', CourseViewSet, basename='api-courses')
router.register(r'departments', DepartmentViewSet, basename='api-departments')

urlpatterns = [
    # Saari APIs 'api/' ke raste par milengi
    path('api/', include(router.urls)), 
    path('chatbot-api/', views.chatbot_response, name='chatbot_api'),
]