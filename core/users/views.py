import os
from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render

from .models import Application, Recruiter, UserProfile
from .speech import convert_speech_to_text
from .ai_generator import generate_portfolio, detect_profession_and_skills
from .tts import generate_voice_intro
from .pdf_generator import create_resume_pdf
from .skill_verification import get_mcq_test_from_text, score_answers

from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required


# =========================
# Recruiter Registration
# =========================
def recruiter_register(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")
        company_name = request.POST.get("company_name")
        email = request.POST.get("email")
        location = request.POST.get("location")
        required_skills = request.POST.get("required_skills")

        user = User.objects.create_user(username=username, password=password)

        Recruiter.objects.create(
            user=user,
            company_name=company_name,
            email=email,
            location_text=location.strip().lower(),
            required_skills=required_skills.lower().strip()
        )

        login(request, user)
        return redirect("dashboard")

    return render(request, "users/recruiter_register.html")


# =========================
# Voice Upload + Portfolio Generation
# =========================
def index(request):

    if request.method == "POST":

        full_name = request.POST.get("full_name", "User").strip() or "User"
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        location_text = request.POST.get("location_text", "").strip().lower()

        audio = request.FILES.get("audio")

        if not audio:
            messages.error(request, "Please upload an audio file.")
            return redirect("index")

        # Save uploaded audio
        upload_rel_path = f"uploads/{audio.name}"

        upload_abs_path = os.path.join(settings.MEDIA_ROOT, "uploads")
        os.makedirs(upload_abs_path, exist_ok=True)

        audio_file_abs = os.path.join(upload_abs_path, audio.name)

        with open(audio_file_abs, "wb+") as f:
            for chunk in audio.chunks():
                f.write(chunk)

        # Speech to text
        spoken_text = convert_speech_to_text(audio_file_abs)

        # Detect profession
        profession, skills = detect_profession_and_skills(spoken_text)
        skill = profession.lower()

        # Generate portfolio
        portfolio_text = generate_portfolio(
            spoken_text,
            name=full_name,
            location=location_text,
            email=email,
            phone=phone,
        )

        # Generate voice intro
        voices_dir = os.path.join(settings.MEDIA_ROOT, "voices")
        os.makedirs(voices_dir, exist_ok=True)

        voice_filename = f"intro_{full_name.replace(' ', '_')}.mp3"
        voice_abs_path = os.path.join(voices_dir, voice_filename)

        try:
            generate_voice_intro(portfolio_text[:500], voice_abs_path)
            voice_rel_path = f"voices/{voice_filename}"

        except Exception as e:
            voice_rel_path = ""
            messages.warning(request, f"TTS failed: {e}")

        # Save user profile
        user = UserProfile.objects.create(
            full_name=full_name,
            email=email or None,
            phone=phone,
            location_text=location_text,
            skill=skill,
            raw_spoken_text=spoken_text,
            portfolio_text=portfolio_text,
            uploaded_audio=upload_rel_path,
            voice_intro=voice_rel_path or None,
        )

        return redirect("portfolio", user_id=user.id)

    return render(request, "users/index.html")


# =========================
# Portfolio View
# =========================
def portfolio_view(request, user_id):

    user = get_object_or_404(UserProfile, id=user_id)

    skill_map = {
        "driver": "driving",
        "tailoring professional": "tailoring",
        "cook": "cooking",
        "farmer": "farming",
        "construction worker": "construction"
    }

    user_skill = user.skill.lower().strip()
    search_skill = skill_map.get(user_skill, user_skill)

    recruiters = Recruiter.objects.filter(
        location_text__icontains=user.location_text.strip().lower(),
        required_skills__icontains=search_skill
    )

    return render(
        request,
        "users/portfolio.html",
        {
            "user": user,
            "recruiters": recruiters,
        },
    )


# =========================
# Skill Test
# =========================
def skill_test_view(request, user_id):

    user = get_object_or_404(UserProfile, id=user_id)

    # If questions not in session, generate them
    if "mcq_questions" not in request.session:
        questions, detected_skill = get_mcq_test_from_text(user.raw_spoken_text)

        request.session["mcq_questions"] = [
            {"q": q, "options": opts, "correct": correct}
            for (q, opts, correct) in questions
        ]

        request.session["detected_skill"] = detected_skill

    stored = request.session.get("mcq_questions", [])
    detected_skill = request.session.get("detected_skill")

    recon = [(x["q"], x["options"], x["correct"]) for x in stored]

    # ======================
    # POST → calculate score
    # ======================
    if request.method == "POST":

        answers = []

        for i in range(len(recon)):
            val = request.POST.get(f"q{i}")

            if val is None:
                answers.append(-1)
            else:
                answers.append(int(val))

        score = score_answers(recon, answers)

        user.verification_score = score
        user.save()

        # clear session questions
        request.session.pop("mcq_questions", None)
        request.session.pop("detected_skill", None)

        return render(
            request,
            "users/skill_result.html",
            {
                "user": user,
                "score": score,
                "detected_skill": detected_skill
            }
        )

    # ======================
    # GET → show questions
    # ======================
    view_questions = []

    for i, (q, opts, correct) in enumerate(recon):
        view_questions.append({
            "idx": i,
            "q": q,
            "options": list(enumerate(opts))
        })

    return render(
        request,
        "users/skill_test.html",
        {
            "user": user,
            "questions": view_questions,
            "detected_skill": detected_skill
        }
    )
# =========================
# Resume Download
# =========================
def download_resume(request, user_id):

    user = get_object_or_404(UserProfile, id=user_id)

    pdf_dir = os.path.join(settings.MEDIA_ROOT, "resumes")
    os.makedirs(pdf_dir, exist_ok=True)

    filename = f"resume_{user.full_name.replace(' ', '_')}_{user.id}.pdf"
    abs_path = os.path.join(pdf_dir, filename)

    create_resume_pdf(
        abs_path,
        name=user.full_name,
        location=user.location_text,
        email=user.email or "",
        phone=user.phone or "",
        portfolio_text=user.portfolio_text,
    )

    return FileResponse(open(abs_path, "rb"), as_attachment=True, filename=filename)


# =========================
# Apply Job
# =========================
def apply_job(request, user_id, recruiter_id):

    user = get_object_or_404(UserProfile, id=user_id)
    recruiter = get_object_or_404(Recruiter, id=recruiter_id)

    if request.method == "POST":

        message = request.POST.get("message", "").strip()

        Application.objects.create(
            user=user,
            recruiter=recruiter,
            message=message
        )

        subject = f"New Application from {user.full_name}"

        body = (
            f"Candidate: {user.full_name}\n"
            f"Location: {user.location_text}\n"
            f"Skill: {user.skill}\n"
            f"Verification Score: {user.verification_score}%\n\n"
            f"Portfolio:\n{user.portfolio_text}\n\n"
            f"Candidate Message:\n{message}\n"
        )

        try:
            send_mail(
                subject,
                body,
                settings.DEFAULT_FROM_EMAIL,
                [recruiter.email],
                fail_silently=False
            )

            messages.success(
                request,
                f"Applied successfully! (Email sent to {recruiter.email})"
            )

        except Exception as e:
            messages.warning(request, f"Applied saved, but email failed: {e}")

        return redirect("portfolio", user_id=user.id)

    return render(request, "users/apply.html", {"user": user, "recruiter": recruiter})


# =========================
# Recruiter Dashboard
# =========================
@login_required
def recruiter_dashboard(request):

    recruiter = get_object_or_404(Recruiter, user=request.user)

    applications = Application.objects.filter(
        recruiter=recruiter
    ).select_related("user").order_by("-applied_at")

    return render(
        request,
        "users/dashboard.html",
        {
            "recruiter": recruiter,
            "applications": applications,
        },
    )