from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('video_processor', '0002_video_languages'),
    ]

    operations = [
        migrations.AddField(
            model_name='video',
            name='error_message',
            field=models.TextField(blank=True, default=''),
        ),
        migrations.AddField(
            model_name='video',
            name='processing_started_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
