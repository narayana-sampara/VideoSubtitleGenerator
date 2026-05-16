from django.contrib import admin

from .models import Subtitle, SupportedLanguage, UsageLog, UserSubscription, Video


@admin.register(SupportedLanguage)
class SupportedLanguageAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "name",
        "whisper_code",
        "is_active",
        "supports_transcription",
        "supports_alignment",
        "sort_order",
    )
    list_filter = ("is_active", "supports_transcription", "supports_alignment")
    search_fields = ("code", "name", "whisper_code")
    ordering = ("sort_order", "name")


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "plan",
        "status",
        "monthly_video_limit",
        "monthly_processing_seconds",
        "max_video_duration_seconds",
        "current_period_end",
    )
    list_filter = ("plan", "status")
    search_fields = ("user__username", "user__email", "provider_subscription_id")


@admin.register(UsageLog)
class UsageLogAdmin(admin.ModelAdmin):
    list_display = (
        "created_at",
        "user",
        "action",
        "video",
        "language_code",
        "quantity",
        "processing_seconds",
    )
    list_filter = ("action", "language_code")
    search_fields = ("user__username", "video__title", "language_code")
    readonly_fields = ("created_at",)


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "language", "status", "progress", "uploaded_at", "processed_at")
    list_filter = ("status", "language")
    search_fields = ("title", "user__username")


@admin.register(Subtitle)
class SubtitleAdmin(admin.ModelAdmin):
    list_display = ("video", "language", "created_at")
    list_filter = ("language",)
    search_fields = ("video__title", "language")
