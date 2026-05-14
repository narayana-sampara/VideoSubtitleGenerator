from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from api.v1.serializers import VideoUploadSerializer
from video_processor.models import SupportedLanguage


class SupportedLanguageTests(TestCase):
    def test_seeded_southeast_asian_languages_are_active(self):
        languages = SupportedLanguage.objects.filter(code__in=["ms", "th", "vi"], is_active=True)
        self.assertEqual(languages.count(), 3)

    def test_supported_languages_api_returns_seeded_languages(self):
        response = self.client.get("/api/v1/languages/")
        self.assertEqual(response.status_code, 200)
        codes = {item["code"] for item in response.json()}
        self.assertTrue({"ms", "th", "vi"}.issubset(codes))

    def test_upload_serializer_rejects_unsupported_language(self):
        upload = SimpleUploadedFile("clip.mp4", b"video-content", content_type="video/mp4")
        serializer = VideoUploadSerializer(
            data={"title": "Clip", "language": "zz", "video_file": upload}
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("language", serializer.errors)
