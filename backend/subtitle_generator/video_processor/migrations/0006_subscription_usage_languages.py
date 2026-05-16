from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def seed_supported_languages(apps, schema_editor):
    SupportedLanguage = apps.get_model("video_processor", "SupportedLanguage")
    languages = [
        ("en", "English", 10),
        ("hi", "Hindi", 20),
        ("ta", "Tamil", 30),
        ("te", "Telugu", 40),
        ("es", "Spanish", 50),
        ("ms", "Malay", 60),
        ("th", "Thai", 70),
        ("vi", "Vietnamese", 80),
    ]

    for code, name, sort_order in languages:
        SupportedLanguage.objects.update_or_create(
            code=code,
            defaults={
                "name": name,
                "whisper_code": code,
                "is_active": True,
                "supports_transcription": True,
                "supports_alignment": True,
                "sort_order": sort_order,
            },
        )


def create_default_subscriptions(apps, schema_editor):
    app_label, model_name = settings.AUTH_USER_MODEL.split(".")
    User = apps.get_model(app_label, model_name)
    UserSubscription = apps.get_model("video_processor", "UserSubscription")

    for user in User.objects.all():
        UserSubscription.objects.get_or_create(user_id=user.pk)


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("video_processor", "0005_video_user"),
    ]

    operations = [
        migrations.CreateModel(
            name="SupportedLanguage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(db_index=True, max_length=16, unique=True)),
                ("name", models.CharField(max_length=64)),
                ("whisper_code", models.CharField(blank=True, default="", max_length=16)),
                ("is_active", models.BooleanField(default=True)),
                ("supports_transcription", models.BooleanField(default=True)),
                ("supports_alignment", models.BooleanField(default=True)),
                ("sort_order", models.PositiveSmallIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "ordering": ["sort_order", "name"],
            },
        ),
        migrations.CreateModel(
            name="UserSubscription",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "plan",
                    models.CharField(
                        choices=[("free", "Free"), ("pro", "Pro"), ("enterprise", "Enterprise")],
                        default="free",
                        max_length=32,
                    ),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("active", "Active"),
                            ("trialing", "Trialing"),
                            ("past_due", "Past due"),
                            ("canceled", "Canceled"),
                            ("expired", "Expired"),
                        ],
                        default="active",
                        max_length=32,
                    ),
                ),
                ("monthly_video_limit", models.PositiveIntegerField(default=10)),
                ("monthly_processing_seconds", models.PositiveIntegerField(default=1800)),
                ("max_video_duration_seconds", models.PositiveIntegerField(default=30)),
                ("current_period_start", models.DateTimeField(blank=True, null=True)),
                ("current_period_end", models.DateTimeField(blank=True, null=True)),
                ("provider_subscription_id", models.CharField(blank=True, default="", max_length=255)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "user",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="subscription",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["user__username"],
            },
        ),
        migrations.RunPython(create_default_subscriptions, migrations.RunPython.noop),
        migrations.CreateModel(
            name="UsageLog",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "action",
                    models.CharField(
                        choices=[
                            ("upload", "Upload"),
                            ("processing_started", "Processing started"),
                            ("processing_completed", "Processing completed"),
                            ("processing_failed", "Processing failed"),
                        ],
                        db_index=True,
                        max_length=32,
                    ),
                ),
                ("quantity", models.PositiveIntegerField(default=1)),
                ("processing_seconds", models.PositiveIntegerField(default=0)),
                ("metadata", models.JSONField(blank=True, default=dict)),
                ("language_code", models.CharField(blank=True, default="", max_length=16)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                (
                    "language",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="usage_logs",
                        to="video_processor.supportedlanguage",
                    ),
                ),
                (
                    "subscription",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="usage_logs",
                        to="video_processor.usersubscription",
                    ),
                ),
                (
                    "user",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="usage_logs",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "video",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="usage_logs",
                        to="video_processor.video",
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
        migrations.RunPython(seed_supported_languages, migrations.RunPython.noop),
    ]
