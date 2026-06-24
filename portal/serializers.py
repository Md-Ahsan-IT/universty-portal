from rest_framework import serializers
from .models import Student, Course, Department

# 1. Department Serializer
class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = '__all__'  # Yeh automatic saare columns ko JSON bana dega

# 2. Course Serializer
class CourseSerializer(serializers.ModelSerializer):
    # Yeh line department ka naam bhi sath dikhaye gi clear text mein
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'code', 'credits', 'department', 'department_name']

# 3. Student Serializer
class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = '__all__'