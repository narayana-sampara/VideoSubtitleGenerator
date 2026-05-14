from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import SupportedLanguage, UsageLog, UserSubscription, Video
from django.urls import reverse
from .tasks import process_video_task
from collections import defaultdict

STALE_PROCESSING_TIMEOUT_MINUTES = 240


def refresh_stale_video(video):
    video.mark_stale_as_failed(timeout_minutes=STALE_PROCESSING_TIMEOUT_MINUTES)
    return video


def processed_videos_list(request):
    """
    Displays a list of all completely processed videos, grouped by title.
    """
    completed_videos = Video.objects.filter(status='complete').order_by('title', '-processed_at')
    
    # Group videos by title to represent the folder structure
    videos_by_title = defaultdict(list)
    for video in completed_videos:
        videos_by_title[video.title].append(video)
        
    return render(request, 'video_processor/processed_list.html', {'videos_by_title': videos_by_title.items()})

@require_POST
def delete_video(request, video_id):
    """
    Deletes a video and all its associated files from the disk and database.
    """
    video = get_object_or_404(Video, id=video_id)
    video_title = video.title
    video.delete()
    messages.success(request, f"Successfully deleted video '{video_title}' and all its associated files.")
    return redirect('video_processor:video_library')

def upload_video(request):
    """
    Handles the video upload form and triggers the background processing task.
    """
    supported_languages = SupportedLanguage.objects.filter(is_active=True)

    if request.method == 'POST':
        title = request.POST.get('title')
        video_file = request.FILES.get('video_file')
        languages = request.POST.getlist('languages') # Get the list of selected languages
        language = request.POST.get('language') or (languages[0] if languages else 'en')
        print(f"Received upload: title={title}, video_file={video_file}, language={language}")
        if language != 'auto' and not supported_languages.filter(code=language).exists():
            messages.error(request, "Unsupported language selected.")
            return render(request, 'video_processor/upload.html', {'supported_languages': supported_languages})

        if title and video_file and language:
            user = request.user if request.user.is_authenticated else None
            video = Video.objects.create(
                user=user,
                title=title,
                original_video=video_file,
                language=language,
                languages=[language]
            )
            subscription = None
            if user:
                subscription, _ = UserSubscription.objects.get_or_create(user=user)
            UsageLog.objects.create(
                user=user,
                subscription=subscription,
                video=video,
                language=supported_languages.filter(code=language).first(),
                language_code=language,
                action=UsageLog.ACTION_UPLOAD,
            )
            # Trigger the background task
            process_video_task.delay(video.id)
            return redirect(reverse('video_processor:video_status', args=[video.id]))
            
    return render(request, 'video_processor/upload.html', {'supported_languages': supported_languages})

def video_status(request, video_id):
    """
    Displays the status of a video processing task.
    """
    try:
        video = Video.objects.get(id=video_id)
    except Video.DoesNotExist:
        return render(request, 'video_processor/not_found.html')

    refresh_stale_video(video)
    return render(request, 'video_processor/status.html', {'video': video})
