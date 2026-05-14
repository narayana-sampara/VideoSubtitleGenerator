from django.core.management.base import BaseCommand
from django.db import connection, transaction

from video_processor.models import Video


class Command(BaseCommand):
    help = "Repair known SQLite schema drift for the video_processor_video table."

    def handle(self, *args, **options):
        if connection.vendor != "sqlite":
            self.stdout.write("Schema repair is only needed for SQLite; skipping.")
            return

        table_name = Video._meta.db_table
        existing_columns = self._get_existing_columns(table_name)
        repair_fields = [
            "user",
            "languages",
            "language",
            "progress",
            "processing_started_at",
            "error_message",
        ]

        missing_fields = [
            Video._meta.get_field(field_name)
            for field_name in repair_fields
            if Video._meta.get_field(field_name).column not in existing_columns
        ]

        if missing_fields:
            with connection.schema_editor() as schema_editor:
                for field in missing_fields:
                    schema_editor.add_field(Video, field)
                    self.stdout.write(f"Added missing column: {table_name}.{field.column}")
        else:
            self.stdout.write("No missing video_processor_video columns found.")

        self._backfill_video_defaults()

    def _get_existing_columns(self, table_name):
        with connection.cursor() as cursor:
            description = connection.introspection.get_table_description(cursor, table_name)
        return {column.name for column in description}

    def _backfill_video_defaults(self):
        with transaction.atomic():
            Video.objects.filter(language__isnull=True).update(language="en")
            Video.objects.filter(progress__isnull=True).update(progress=0)
            for video in Video.objects.filter(languages=[]):
                if video.language:
                    video.languages = [video.language]
                    video.save(update_fields=["languages"])
