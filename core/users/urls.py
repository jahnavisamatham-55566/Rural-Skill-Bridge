from django.urls import path
from . import views
from django.contrib.auth import views as auth_views


urlpatterns = [
    path("", views.index, name="index"),
    path("portfolio/<int:user_id>/", views.portfolio_view, name="portfolio"),
    path("skill-test/<int:user_id>/", views.skill_test_view, name="skill_test"),
    path("resume/<int:user_id>/", views.download_resume, name="download_resume"),
    path("apply/<int:user_id>/<int:recruiter_id>/", views.apply_job, name="apply_job"),
    path("dashboard/", views.recruiter_dashboard, name="dashboard"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("register/", views.recruiter_register, name="recruiter_register"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]