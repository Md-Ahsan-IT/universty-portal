from django.contrib import admin
from .models import Department, Course, Student, Enrollment

# Saari tables ko dashboard par visual dekhne ke liye register karein
admin.site.register(Department)
admin.site.register(Course)
admin.site.register(Student)
admin.site.register(Enrollment)