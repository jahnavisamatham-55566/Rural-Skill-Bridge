from django.contrib import admin
from .models import UserProfile, Recruiter, Application

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "location_text", "skill", "verification_score", "created_at")
    search_fields = ("full_name", "email", "location_text", "skill")

@admin.register(Recruiter)
class RecruiterAdmin(admin.ModelAdmin):
    list_display = ("company_name", "email", "location_text", "created_at")
    search_fields = ("company_name", "email", "location_text")

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("user", "recruiter", "applied_at")
    search_fields = ("user__full_name", "recruiter__company_name")