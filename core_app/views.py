from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import UserProfile
from .adzuna import fetch_jobs, fetch_jobs_for_keywords
from django.http import HttpResponse

@login_required
def make_admin(request):
    if request.user.email.lower() == 'sandeshbhandari6307@gmail.com' or request.user.email.lower() == 'info.aamodpaudel@gmail.com':
        request.user.is_staff = True
        request.user.is_superuser = True
        request.user.save()
        return HttpResponse("<h3>Success! You are now an Admin.</h3><br><a href='/admin/'>Go to Admin Dashboard &rarr;</a>")
    return HttpResponse("Unauthorized.")


def landing_page(request):
    return render(request, 'core_app/landing.html')


def get_display_name(user):
    full_name = user.get_full_name()
    if full_name.strip():
        return full_name
    if user.username and not user.username.startswith('user_'):
        return user.username
    return user.email.split('@')[0] if user.email else 'there'


def get_profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


@login_required
def dashboard(request):
    profile = get_profile(request.user)

    matching_jobs = []
    if profile.resume_uploaded:
        # Use keywords from the resume if parsed, else default tech keywords
        keywords = profile.resume_keywords or "software engineer"
        matching_jobs = fetch_jobs(keywords=keywords, results=5)

    context = {
        'user': request.user,
        'display_name': get_display_name(request.user),
        'active_tab': 'home',
        'has_resume': profile.resume_uploaded,
        'resume_filename': profile.resume_filename,
        'matching_jobs': matching_jobs,
    }
    return render(request, 'core_app/dashboard.html', context)


@login_required
def matches(request):
    profile = get_profile(request.user)

    jobs = []
    if profile.resume_uploaded:
        keywords = profile.resume_keywords or "software engineer"
        jobs = fetch_jobs(keywords=keywords, results=20)

    context = {
        'user': request.user,
        'display_name': get_display_name(request.user),
        'active_tab': 'matches',
        'has_resume': profile.resume_uploaded,
        'jobs': jobs,
    }
    return render(request, 'core_app/matches.html', context)


@login_required
def jobs(request):
    profile = get_profile(request.user)
    query = request.GET.get('q', 'software engineer')
    job_list = fetch_jobs(keywords=query, results=20)

    context = {
        'user': request.user,
        'display_name': get_display_name(request.user),
        'active_tab': 'jobs',
        'has_resume': profile.resume_uploaded,
        'jobs': job_list,
        'query': query,
    }
    return render(request, 'core_app/jobs.html', context)


@login_required
def tracker(request):
    profile = get_profile(request.user)
    context = {
        'user': request.user,
        'display_name': get_display_name(request.user),
        'active_tab': 'tracker',
        'has_resume': profile.resume_uploaded,
        'applications': []
    }
    return render(request, 'core_app/tracker.html', context)


@login_required
def resume(request):
    profile = get_profile(request.user)

    if request.method == 'POST' and request.FILES.get('resume'):
        uploaded_file = request.FILES['resume']
        allowed = ['.pdf', '.doc', '.docx']
        ext = '.' + uploaded_file.name.rsplit('.', 1)[-1].lower()
        if ext in allowed and uploaded_file.size <= 10 * 1024 * 1024:
            import cloudinary.uploader
            from django.conf import settings

            cloud_cfg = settings.CLOUDINARY_STORAGE
            # Only upload to Cloudinary if credentials are configured
            resume_url = ''
            if cloud_cfg.get('CLOUD_NAME') and cloud_cfg.get('API_KEY'):
                import cloudinary
                cloudinary.config(
                    cloud_name=cloud_cfg['CLOUD_NAME'],
                    api_key=cloud_cfg['API_KEY'],
                    api_secret=cloud_cfg['API_SECRET'],
                    secure=True,
                )
                result = cloudinary.uploader.upload(
                    uploaded_file,
                    resource_type='raw',
                    folder=f'sharedspace/resumes/{request.user.id}',
                    public_id=uploaded_file.name.rsplit('.', 1)[0],
                    use_filename=True,
                    unique_filename=False,
                    overwrite=True,
                )
                resume_url = result.get('secure_url', '')
            else:
                # Cloudinary not configured — fall back to local disk
                import os
                save_dir = os.path.join(str(settings.MEDIA_ROOT), 'resumes', str(request.user.id))
                os.makedirs(save_dir, exist_ok=True)
                save_path = os.path.join(save_dir, uploaded_file.name)
                with open(save_path, 'wb') as dest:
                    for chunk in uploaded_file.chunks():
                        dest.write(chunk)

            profile.resume_uploaded = True
            profile.resume_filename = uploaded_file.name
            profile.resume_url = resume_url
            profile.resume_uploaded_at = timezone.now()
            profile.resume_keywords = 'software engineer'
            profile.save()
            return redirect('dashboard')


    context = {
        'user': request.user,
        'display_name': get_display_name(request.user),
        'active_tab': 'resume',
        'has_resume': profile.resume_uploaded,
        'resume_filename': profile.resume_filename,
    }
    return render(request, 'core_app/resume.html', context)
