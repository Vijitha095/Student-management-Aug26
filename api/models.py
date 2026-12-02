from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    ROLE_CHOICES = [
        ('Recruiter', 'Recruiter'),
        ('Applicant', 'Applicant'),
    ]
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='profile')
    profilepic = models.ImageField(upload_to='profilepics/', blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Applicant')

    def __str__(self):
        return f"{self.owner.username} - {self.role}"

class Job(models.Model):
    JOBTYPE_CHOICES = [
        ('Full-time', 'Full-time'),
        ('Part-time', 'Part-time'),
        ('Remote', 'Remote'),
        ('Internship', 'Internship'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField()
    companyname = models.CharField(max_length=200)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    deadline = models.DateField()
    addeddate = models.DateTimeField(auto_now_add=True)
    experience = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jobs')
    jobtype = models.CharField(max_length=20, choices=JOBTYPE_CHOICES, default='Full-time')

    def __str__(self):
        return self.title

class Application(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    resume = models.FileField(upload_to='resumes/')

    class Meta:
        unique_together = ('owner', 'job')

    def __str__(self):
        return f"{self.owner.username} -> {self.job.title}"