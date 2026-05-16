from django.db import models
from django.conf import settings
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


class SupportedLanguage(models.Model):
    """
    Language options that can be selected for transcription/subtitle generation.
    """
    code = models.CharField(max_length=16, unique=True, db_index=True)
    name = models.CharField(max_length=64)
    whisper_code = models.CharField(max_length=16, blank=True, default="")
    is_active = models.BooleanField(default=True)
    supports_transcription = models.BooleanField(default=True)
    supports_alignment = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class UserSubscription(models.Model):
    """
    Stores subscription and quota settings for a user.
    """
    PLAN_FREE = "free"
    PLAN_PRO = "pro"
    PLAN_ENTERPRISE = "enterprise"
    PLAN_CHOICES = [
        (PLAN_FREE, "Free"),
        (PLAN_PRO, "Pro"),
        (PLAN_ENTERPRISE, "Enterprise"),
    ]

    STATUS_ACTIVE = "active"
    STATUS_TRIALING = "trialing"
    STATUS_PAST_DUE = "past_due"
    STATUS_CANCELED = "canceled"
    STATUS_EXPIRED = "expired"
    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Active"),
        (STATUS_TRIALING, "Trialing"),
        (STATUS_PAST_DUE, "Past due"),
        (STATUS_CANCELED, "Canceled"),
        (STATUS_EXPIRED, "Expired"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        related_name="subscription",
        on_delete=models.CASCADE,
    )
    plan = models.CharField(max_length=32, choices=PLAN_CHOICES, default=PLAN_FREE)
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    monthly_video_limit = models.PositiveIntegerField(default=10)
    monthly_processing_seconds = models.PositiveIntegerField(default=1800)
    max_video_duration_seconds = models.PositiveIntegerField(default=30)
    current_period_start = models.DateTimeField(null=True, blank=True)
    current_period_end = models.DateTimeField(null=True, blank=True)
    provider_subscription_id = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["user__username"]

    def __str__(self):
        return f"{self.user} - {self.get_plan_display()}"

    @property
    def is_active(self):
        return self.status in {self.STATUS_ACTIVE, self.STATUS_TRIALING}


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
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='videos',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=255)
    original_video = models.FileField(upload_to='videos/original/')
    processed_video = models.FileField(upload_to=get_processed_video_path, null=True, blank=True)
    languages = models.JSONField(default=list)  # To store selected languages
    language = models.CharField(max_length=16, default='en')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    progress = models.PositiveSmallIntegerField(default=0)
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
        self.progress = 100
        self.save(update_fields=['status', 'error_message', 'progress'])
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


class UsageLog(models.Model):
    """
    Auditable usage events for quota tracking and billing reconciliation.
    """
    ACTION_UPLOAD = "upload"
    ACTION_PROCESSING_STARTED = "processing_started"
    ACTION_PROCESSING_COMPLETED = "processing_completed"
    ACTION_PROCESSING_FAILED = "processing_failed"
    ACTION_CHOICES = [
        (ACTION_UPLOAD, "Upload"),
        (ACTION_PROCESSING_STARTED, "Processing started"),
        (ACTION_PROCESSING_COMPLETED, "Processing completed"),
        (ACTION_PROCESSING_FAILED, "Processing failed"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="usage_logs",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    subscription = models.ForeignKey(
        UserSubscription,
        related_name="usage_logs",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    video = models.ForeignKey(
        Video,
        related_name="usage_logs",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    language = models.ForeignKey(
        SupportedLanguage,
        related_name="usage_logs",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    language_code = models.CharField(max_length=16, blank=True, default="")
    action = models.CharField(max_length=32, choices=ACTION_CHOICES, db_index=True)
    quantity = models.PositiveIntegerField(default=1)
    processing_seconds = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} for {self.user or 'anonymous'} at {self.created_at}"
