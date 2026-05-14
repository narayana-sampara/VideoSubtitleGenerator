from django.db import migrations, models


def backfill_language(apps, schema_editor):
    Video = apps.get_model('video_processor', 'Video')
    for video in Video.objects.all():
        language = 'en'
        if video.languages:
            language = video.languages[0]
        video.language = language
        video.progress = 100 if video.status in ('complete', 'failed') else 0
        video.save(update_fields=['language', 'progress'])


class Migration(migrations.Migration):

    dependencies = [
        ('video_processor', '0003_video_processing_started_at_video_error_message'),
    ]

    operations = [
        migrations.AddField(
            model_name='video',
            name='language',
            field=models.CharField(default='en', max_length=16),
        ),
        migrations.AddField(
            model_name='video',
            name='progress',
            field=models.PositiveSmallIntegerField(default=0),
        ),
        migrations.RunPython(backfill_language, migrations.RunPython.noop),
    ]
