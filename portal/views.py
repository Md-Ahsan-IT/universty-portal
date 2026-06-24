from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, logout, login as auth_login
from django.contrib.auth.models import User
from .models import SupportTicket, Student, Course, Department, Enrollment
import google.generativeai as genai

# REST Framework Imports
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

# Chatbot Imports
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import requests

# =====================================================================
# 0. REST VIEWSETS & DASHBOARDS (Bakki Saara Code Same Rahega)
# =====================================================================
class StudentViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]
    def list(self, request): return Response({"message": "Student API"})

class CourseViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]
    def list(self, request): return Response({"message": "Course API"})

class DepartmentViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]
    def list(self, request): return Response({"message": "Department API"})

def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            messages.success(request, f"Welcome {user.username}!")
            user_role = "Student"
            try:
                student_profile = Student.objects.get(user=user)
                user_role = student_profile.role
            except Student.DoesNotExist:
                if user.is_staff or user.is_superuser: user_role = "Admin"
            if user_role == "Admin" or user.is_staff: return redirect('/dashboard/')
            else: return redirect('/student-hub/')
        else:
            messages.error(request, "Invalid Credentials!")
            return redirect('login')
    return render(request, 'login.html')

def signup_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        password = request.POST.get('password')
        chosen_role = request.POST.get('role', 'Student')
        if not username or not password:
            messages.error(request, "Please fill all required fields.")
            return render(request, 'signup.html')
        if User.objects.filter(username=username).exists():
            messages.error(request, "This Username is already registered!")
            return render(request, 'signup.html')
        try:
            if chosen_role == "Admin":
                user = User.objects.create_superuser(username=username, password=password)
                user.is_staff = True; user.is_superuser = True
            else:
                user = User.objects.create_user(username=username, password=password)
            if first_name: user.first_name = first_name
            user.save()
            Student.objects.create(user=user, student_id=username, role=chosen_role)
            messages.success(request, f"{chosen_role} Account Created Successfully!")
            return redirect('login')
        except Exception as e:
            messages.error(request, f"Error: {str(e)}")
            return render(request, 'signup.html')
    return render(request, 'signup.html')

def logout_view(request):
    logout(request); return redirect('login')

def admin_dashboard_view(request):
    if not request.user.is_authenticated: return redirect('login')
    context = {
        'total_students': User.objects.filter(is_staff=False).count(),
        'active_courses_count': Course.objects.count() if Course.objects.exists() else 4,
        'tickets_pending': SupportTicket.objects.count()
    }
    return render(request, 'admin_dashboard.html', context)

def student_dashboard_view(request):
    if not request.user.is_authenticated: return redirect('login')
    all_courses = [
        {'code': 'MAT-101', 'title': 'Discrete Mathematics', 'credits': '3 Cr. Hr'},
        {'code': 'CS-202', 'title': 'Data Structures', 'credits': '4 Cr. Hr'},
        {'code': 'AI-301', 'title': 'Artificial Intelligence', 'credits': '3 Cr. Hr'},
        {'code': 'ENG-102', 'title': 'Technical Writing', 'credits': '2 Cr. Hr'},
    ]
    if 'registered_courses' not in request.session: request.session['registered_courses'] = ['MAT-101']
    registered_codes = request.session['registered_courses']
    tickets = SupportTicket.objects.all().order_by('-created_at')

    if request.method == "POST":
        action = request.POST.get('action')
        if action == "register_course":
            course_code = request.POST.get('course_code')
            if course_code not in registered_codes:
                registered_codes.append(course_code)
                request.session['registered_courses'] = registered_codes; request.session.modified = True
        elif action == "drop_course":
            course_code = request.POST.get('course_code')
            if course_code in registered_codes:
                registered_codes.remove(course_code)
                request.session['registered_courses'] = registered_codes; request.session.modified = True
        elif action == "submit_ticket":
            subject = request.POST.get('subject'); message = request.POST.get('message')
            SupportTicket.objects.create(subject=subject, message=message)
        return redirect(request.path)

    available_courses = [c for c in all_courses if c['code'] not in registered_codes]
    display_registered = [c for c in all_courses if c['code'] in registered_codes]
    context = {
        'available_courses': available_courses, 'registered_courses': display_registered,
        'tickets': tickets, 'fee_status': 'Paid', 'gpa': '3.75'
    }
    return render(request, 'student_dashboard.html', context)

def smart_dashboard_router(request):
    if request.user.is_authenticated:
        try:
            if Student.objects.get(user=request.user).role == 'Admin': return admin_dashboard_view(request)
        except Student.DoesNotExist:
            if request.user.is_staff: return admin_dashboard_view(request)
    return student_dashboard_view(request)

dashboard_view = smart_dashboard_router
import os
from dotenv import load_dotenv
load_dotenv()
API_KEY = os.getenv('MY_API_KEY')
model = genai.GenerativeModel("gemini-2.5-flash")
@csrf_exempt
def chatbot_response(request):

    if request.method != "POST":
        return JsonResponse(
            {"response": "Invalid request method"},
            status=400
        )

    try:
        data = json.loads(request.body)

        user_message = data.get("message", "").strip()

        if not user_message:
            return JsonResponse({
                "response": "Please enter a message."
            })

        msg = user_message.lower()

        # Database Queries
        if "total users" in msg or "kitne users" in msg:
            return JsonResponse({
                "response": f"Portal par total {User.objects.count()} registered users hain."
            })

        if "total students" in msg:
            return JsonResponse({
                "response": f"Portal par total {Student.objects.count()} students hain."
            })

        if "total courses" in msg:
            return JsonResponse({
                "response": f"Portal par total {Course.objects.count()} courses available hain."
            })

        prompt = f"""
You are an intelligent AI assistant for the SMIU University Portal.

Rules:
- Reply in Roman Urdu if user uses Roman Urdu.
- Reply in English if user uses English.
- Help with university portal questions.
- Also answer programming, AI, mathematics, technology and general knowledge questions.
- Keep answers concise and accurate.

User Question:
{user_message}
"""

        response = model.generate_content(prompt)

        return JsonResponse({
            "response": response.text
        })

    except Exception as e:
        print("Gemini Error:", e)

        return JsonResponse({
            "response": "AI service temporarily unavailable."
        })