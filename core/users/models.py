from django.db import models

class UserProfile(models.Model):
    full_name = models.CharField(max_length=120, default="User")
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=30, blank=True)

    location_text = models.CharField(max_length=120, default="Hyderabad")
    # Optional for future distance calculations
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)

    raw_spoken_text = models.TextField(blank=True)
    portfolio_text = models.TextField(blank=True)

    uploaded_audio = models.FileField(upload_to="uploads/", blank=True, null=True)
    voice_intro = models.FileField(upload_to="voices/", blank=True, null=True)

    skill = models.CharField(max_length=80, blank=True)  # e.g., Python
    verification_score = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} ({self.location_text})"


from django.contrib.auth.models import User

class Recruiter(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    company_name = models.CharField(max_length=150)
    recruiter_name = models.CharField(max_length=120, blank=True)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)

    location_text = models.CharField(max_length=120, default="Hyderabad")
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)

    required_skills = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name


class Application(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    recruiter = models.ForeignKey(Recruiter, on_delete=models.CASCADE)
    message = models.TextField(blank=True, default="")
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.full_name} -> {self.recruiter.company_name}"