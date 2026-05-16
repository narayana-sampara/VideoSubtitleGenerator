from rest_framework import serializers
from django.contrib.auth import authenticate, get_user_model
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.tokens import RefreshToken

from video_processor.models import SupportedLanguage, UsageLog, UserSubscription, Video

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name')


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    tokens = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'tokens')
        read_only_fields = ('id', 'tokens')

    def validate_email(self, value):
        if value and User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return value

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        UserSubscription.objects.get_or_create(user=user)
        return user

    def get_tokens(self, obj):
        return build_auth_tokens(obj)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(
            request=self.context.get('request'),
            username=attrs.get('username'),
            password=attrs.get('password'),
        )
        if not user:
            raise serializers.ValidationError('Invalid username or password.')
        if not user.is_active:
            raise serializers.ValidationError('This account is disabled.')
        attrs['user'] = user
        return attrs


def build_auth_tokens(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


class VideoUploadSerializer(serializers.ModelSerializer):
    video_file = serializers.FileField(write_only=True, source='original_video')

    class Meta:
        model = Video
        fields = ('id', 'title', 'video_file', 'language')
        read_only_fields = ('id',)

    def create(self, validated_data):
        language = validated_data.get('language') or 'en'
        validated_data['languages'] = [language]
        return super().create(validated_data)

    def validate_language(self, value):
        language = (value or 'auto').strip().lower()
        if language == 'auto':
            return language

        if not SupportedLanguage.objects.filter(code=language, is_active=True).exists():
            raise serializers.ValidationError('Unsupported language.')

        return language


class VideoSerializer(serializers.ModelSerializer):
    original_video_url = serializers.SerializerMethodField()
    processed_video_url = serializers.SerializerMethodField()
    subtitle_urls = serializers.SerializerMethodField()
    token = serializers.SerializerMethodField()

    class Meta:
        model = Video
        fields = (
            'id',
            'title',
            'language',
            'status',
            'progress',
            'error_message',
            'uploaded_at',
            'processing_started_at',
            'processed_at',
            'original_video_url',
            'processed_video_url',
            'subtitle_urls',
            'token',
        )

    def get_token(self, obj):
        token = AccessToken()
        token['video_id'] = str(obj.id)
        return str(token)

    def get_original_video_url(self, obj):
        return self._absolute_url(obj.original_video.url if obj.original_video else None)

    def get_processed_video_url(self, obj):
        return self._absolute_url(obj.processed_video.url if obj.processed_video else None)

    def get_subtitle_urls(self, obj):
        return [
            {
                'language': subtitle.language,
                'url': self._absolute_url(subtitle.srt_file.url if subtitle.srt_file else None),
            }
            for subtitle in obj.subtitles.all()
        ]

    def _absolute_url(self, url):
        if not url:
            return None
        request = self.context.get('request')
        return request.build_absolute_uri(url) if request else url


class SupportedLanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupportedLanguage
        fields = (
            'code',
            'name',
            'supports_transcription',
            'supports_alignment',
        )


class UserSubscriptionSerializer(serializers.ModelSerializer):
    tier_name = serializers.CharField(source='get_plan_display', read_only=True)
    is_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = UserSubscription
        fields = (
            'plan',
            'tier_name',
            'status',
            'is_active',
            'monthly_video_limit',
            'monthly_processing_seconds',
            'max_video_duration_seconds',
            'current_period_start',
            'current_period_end',
            'provider_subscription_id',
        )


class UsageLogSerializer(serializers.ModelSerializer):
    video_title = serializers.CharField(source='video.title', read_only=True, default='')

    class Meta:
        model = UsageLog
        fields = (
            'id',
            'action',
            'quantity',
            'processing_seconds',
            'language_code',
            'video_title',
            'metadata',
            'created_at',
        )


class UsageSummarySerializer(serializers.Serializer):
    subscription = UserSubscriptionSerializer()
    videos_used = serializers.IntegerField()
    videos_remaining = serializers.IntegerField()
    processing_seconds_used = serializers.IntegerField()
    processing_seconds_remaining = serializers.IntegerField()


class CheckoutSessionSerializer(serializers.Serializer):
    plan = serializers.ChoiceField(choices=[UserSubscription.PLAN_PRO, UserSubscription.PLAN_ENTERPRISE])
