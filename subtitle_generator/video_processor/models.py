from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver
import uuid
import os
import shutil
from django.utils.text import slugify
from django.utils import timezone

def get_processed_video_path(instance, filename):
    """
    Generates a unique path for each processed video based on the video's title.
    Example: processed_videos/my-awesome-video/b05efcc8.mp4
    """
    folder_name = slugify(instance.title)
    return os.path.join('processed_videos', folder_name, filename)

class Video(models.Model):
    """
    Represents a video file uploaded by a user for processing.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('complete', 'Complete'),
        ('failed', 'Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    original_video = models.FileField(upload_to='videos/original/')
    processed_video = models.FileField(upload_to=get_processed_video_path, null=True, blank=True)
    languages = models.JSONField(default=list)  # To store selected languages
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processing_started_at = models.DateTimeField(null=True, blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True, default="")

    def __str__(self):
        return self.title

    def is_stale_processing(self, timeout_minutes=30):
        if self.status != 'processing' or not self.processing_started_at:
            return False

        cutoff = timezone.now() - timezone.timedelta(minutes=timeout_minutes)
        return self.processing_started_at < cutoff

    def mark_stale_as_failed(self, timeout_minutes=30):
        if not self.is_stale_processing(timeout_minutes=timeout_minutes):
            return False

        self.status = 'failed'
        self.error_message = "Processing stalled or the worker exited before completion."
        self.save(update_fields=['status', 'error_message'])
        return True

@receiver(post_delete, sender=Video)
def delete_video_files(sender, instance, **kwargs):
    """
    Deletes all files associated with a Video instance when it is deleted.
    This includes the original video, the processed video, its containing folder,
    and all subtitle files.
    """
    # Delete original video file
    if instance.original_video:
        if os.path.isfile(instance.original_video.path):
            os.remove(instance.original_video.path)

    # Delete processed video and its parent folder
    if instance.processed_video:
        if os.path.isfile(instance.processed_video.path):
            # Get the directory of the processed video
            processed_dir = os.path.dirname(instance.processed_video.path)
            # Remove the entire directory
            shutil.rmtree(processed_dir, ignore_errors=True)

    # Subtitles are deleted automatically via the CASCADE relationship,
    # but we should also clean up their files just in case.
    for subtitle in instance.subtitles.all():
        if subtitle.srt_file and os.path.isfile(subtitle.srt_file.path):
            os.remove(subtitle.srt_file.path)

class Subtitle(models.Model):
    """
    Represents a generated subtitle file for a specific video.
    """
    video = models.ForeignKey(Video, related_name='subtitles', on_delete=models.CASCADE)
    language = models.CharField(max_length=10)
    srt_file = models.FileField(upload_to='subtitles/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.language.upper()} subtitles for {self.video.title}"
