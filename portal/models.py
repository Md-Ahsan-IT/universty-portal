from django.db import models
from django.contrib.auth.models import User

class Department(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    def __str__(self): return self.name

class Course(models.Model):
    title = models.CharField(max_length=200)
    code = models.CharField(max_length=15, unique=True)
    credits = models.IntegerField(default=3)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    def __str__(self): return f"{self.code} - {self.title}"

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    student_id = models.CharField(max_length=20, unique=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    role = models.CharField(max_length=20, default="Student") # Track role explicitly
    enrollment_date = models.DateField(auto_now_add=True)
    def __str__(self): return f"{self.user.get_full_name()} ({self.student_id})"

class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    semester = models.CharField(max_length=20, default="Fall 2026")
    grade = models.CharField(max_length=2, blank=True, null=True)
    attendance_percentage = models.IntegerField(default=85) # For student features
    def __str__(self): return f"{self.student.student_id} - {self.course.code}"
from django.db import models

class SupportTicket(models.Model):
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject} ({self.status})"