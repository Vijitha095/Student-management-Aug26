from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from api.models import Profile, Job, Application

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    role = serializers.ChoiceField(choices=['Recruiter', 'Applicant'], required=False, default='Applicant')
    phone = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'role', 'phone']

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists")
        return value

    def create(self, validated_data):
        role = validated_data.pop('role', 'Applicant')
        phone = validated_data.pop('phone', '')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        Profile.objects.create(owner=user, role=role, phone=phone)
        return user

class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='owner.username')
    class Meta:
        model = Profile
        fields = ['id', 'username', 'profilepic', 'phone', 'role']

class JobSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source='owner.username')
    class Meta:
        model = Job
        fields = ['id', 'title', 'description', 'companyname', 'salary', 'deadline', 'addeddate', 'experience', 'location', 'owner', 'jobtype']
        read_only_fields = ['owner', 'addeddate']

    def validate_deadline(self, value):
        if value < timezone.now().date():
            raise serializers.ValidationError("Deadline must not be a past date")
        return value

class ApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ['id', 'owner', 'job', 'resume']
        read_only_fields = ['owner']