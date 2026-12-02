from rest_framework import generics, permissions, viewsets, filters
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from api.models import Profile, Job, Application
from api.serializers import RegisterSerializer, ProfileSerializer, JobSerializer, ApplicationSerializer

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"message": "Registered Successfully", "username": user.username, "token": token.key})

class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_object(self):
        profile, _ = Profile.objects.get_or_create(owner=self.request.user, defaults={'role': 'Applicant'})
        return profile

def get_role(user):
    p = Profile.objects.filter(owner=user).first()
    return p.role if p else None

class JobViewSet(viewsets.ModelViewSet):
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title']
    filterset_fields = ['location', 'salary', 'experience', 'jobtype']
    ordering_fields = ['salary', 'addeddate']

    def get_queryset(self):
        # Only non-expired jobs
        return Job.objects.filter(deadline__gte=timezone.now().date()).order_by('-addeddate')

    def perform_create(self, serializer):
        if get_role(self.request.user) != 'Recruiter':
            raise PermissionDenied("Only Recruiter can create Job")
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        if self.get_object().owner != self.request.user:
            raise PermissionDenied("You can only edit your own Job")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.owner != self.request.user:
            raise PermissionDenied("You can only delete your own Job")
        instance.delete()

class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if get_role(self.request.user) == 'Recruiter':
            return Application.objects.filter(job__owner=self.request.user)
        return Application.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        if get_role(self.request.user) != 'Applicant':
            raise PermissionDenied("Only Applicant can apply")
        job = serializer.validated_data['job']
        if job.deadline < timezone.now().date():
            raise ValidationError("Cannot apply for expired job")
        if Application.objects.filter(owner=self.request.user, job=job).exists():
            raise ValidationError("You already applied for this job")
        serializer.save(owner=self.request.user)

        