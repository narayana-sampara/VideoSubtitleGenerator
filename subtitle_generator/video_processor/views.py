from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Video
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
    if request.method == 'POST':
        title = request.POST.get('title')
        video_file = request.FILES.get('video_file')
        languages = request.POST.getlist('languages') # Get the list of selected languages
        print(f"Received upload: title={title}, video_file={video_file}, languages={languages}")
        if title and video_file and languages:
            video = Video.objects.create(
                title=title,
                original_video=video_file,
                languages=languages  # Save the selected languages
            )
            # Trigger the background task
            process_video_task.delay(video.id)
            return redirect(reverse('video_processor:video_status', args=[video.id]))
            
    return render(request, 'video_processor/upload.html')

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
