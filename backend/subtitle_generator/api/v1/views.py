from django.conf import settings
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
import ffmpeg
import stripe

from api.v1.permissions import VideoAccessPermission
from api.v1.serializers import (
    CheckoutSessionSerializer,
    LoginSerializer,
    SignupSerializer,
    SupportedLanguageSerializer,
    UsageLogSerializer,
    UserSerializer,
    UserSubscriptionSerializer,
    VideoSerializer,
    VideoUploadSerializer,
    build_auth_tokens,
)
from video_processor.models import SupportedLanguage, UsageLog, UserSubscription, Video
from video_processor.tasks import process_video_task


def build_video_token(video):
    token = AccessToken()
    token['video_id'] = str(video.id)
    return str(token)


def plan_config(plan):
    return settings.SUBSCRIPTION_TIERS.get(plan, settings.SUBSCRIPTION_TIERS['free'])


def apply_plan(subscription, plan, status_value=UserSubscription.STATUS_ACTIVE):
    config = plan_config(plan)
    subscription.plan = plan
    subscription.status = status_value
    subscription.monthly_video_limit = config['monthly_video_limit']
    subscription.monthly_processing_seconds = config['monthly_processing_seconds']
    subscription.max_video_duration_seconds = config['max_video_duration_seconds']
    if not subscription.current_period_start:
        subscription.current_period_start = timezone.now()
    if not subscription.current_period_end:
        subscription.current_period_end = timezone.now() + timezone.timedelta(days=30)
    subscription.save()
    return subscription


def current_period_bounds(subscription):
    start = subscription.current_period_start or (timezone.now() - timezone.timedelta(days=30))
    end = subscription.current_period_end or timezone.now()
    return start, end


def usage_summary_for(subscription):
    start, end = current_period_bounds(subscription)
    usage = UsageLog.objects.filter(
        user=subscription.user,
        action=UsageLog.ACTION_UPLOAD,
        created_at__gte=start,
        created_at__lte=end,
    )
    videos_used = usage.count()
    seconds_used = usage.aggregate(total=Sum('processing_seconds'))['total'] or 0
    return {
        'subscription': UserSubscriptionSerializer(subscription).data,
        'videos_used': videos_used,
        'videos_remaining': max(subscription.monthly_video_limit - videos_used, 0),
        'processing_seconds_used': seconds_used,
        'processing_seconds_remaining': max(subscription.monthly_processing_seconds - seconds_used, 0),
    }


def get_video_duration_seconds(video):
    try:
        metadata = ffmpeg.probe(video.original_video.path)
    except ffmpeg.Error:
        return 0

    duration = metadata.get('format', {}).get('duration')
    if not duration:
        return 0
    return int(float(duration) + 0.999)


def validate_quota(user, video_duration_seconds):
    subscription, _ = UserSubscription.objects.get_or_create(user=user)
    if not subscription.is_active:
        return subscription, 'Your subscription is not active.'

    if video_duration_seconds > subscription.max_video_duration_seconds:
        return (
            subscription,
            f'Your {subscription.get_plan_display()} plan allows videos up to '
            f'{subscription.max_video_duration_seconds} seconds.',
        )

    summary = usage_summary_for(subscription)
    if summary['videos_remaining'] < 1:
        return subscription, 'Your monthly upload quota has been reached.'

    if summary['processing_seconds_remaining'] < video_duration_seconds:
        return subscription, 'Your monthly processing quota has been reached.'

    return subscription, None


def plan_from_price_id(price_id):
    for plan, config in settings.SUBSCRIPTION_TIERS.items():
        if config.get('stripe_price_id') == price_id:
            return plan
    return UserSubscription.PLAN_FREE


@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    serializer = SignupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    return Response(
        {
            'user': UserSerializer(user).data,
            **build_auth_tokens(user),
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data, context={'request': request})
    serializer.is_valid(raise_exception=True)
    user = serializer.validated_data['user']
    return Response({'user': UserSerializer(user).data, **build_auth_tokens(user)})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    return Response(UserSerializer(request.user).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
@permission_classes([AllowAny])
def supported_languages(request):
    languages = SupportedLanguage.objects.filter(is_active=True)
    return Response(SupportedLanguageSerializer(languages, many=True).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def subscription_plans(request):
    plans = []
    for plan, config in settings.SUBSCRIPTION_TIERS.items():
        plans.append({
            'plan': plan,
            'name': config['name'],
            'monthly_video_limit': config['monthly_video_limit'],
            'monthly_processing_seconds': config['monthly_processing_seconds'],
            'max_video_duration_seconds': config['max_video_duration_seconds'],
            'stripe_configured': bool(config.get('stripe_price_id')),
        })
    return Response(plans)


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def subscription_detail(request):
    subscription, _ = UserSubscription.objects.get_or_create(user=request.user)
    if request.method == 'PATCH':
        requested_plan = request.data.get('plan')
        if requested_plan == UserSubscription.PLAN_FREE:
            apply_plan(subscription, UserSubscription.PLAN_FREE)
        elif request.user.is_staff and requested_plan in settings.SUBSCRIPTION_TIERS:
            apply_plan(subscription, requested_plan)
        else:
            return Response(
                {'detail': 'Use checkout to upgrade this subscription.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
    return Response(UserSubscriptionSerializer(subscription).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def usage_summary(request):
    subscription, _ = UserSubscription.objects.get_or_create(user=request.user)
    return Response(usage_summary_for(subscription))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def usage_logs(request):
    logs = UsageLog.objects.filter(user=request.user).select_related('video').order_by('-created_at')[:100]
    return Response(UsageLogSerializer(logs, many=True).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_checkout_session(request):
    serializer = CheckoutSessionSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    plan = serializer.validated_data['plan']
    config = plan_config(plan)

    if not settings.STRIPE_SECRET_KEY or not config.get('stripe_price_id'):
        return Response(
            {'detail': 'Stripe is not configured for this plan.'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    stripe.api_key = settings.STRIPE_SECRET_KEY
    session = stripe.checkout.Session.create(
        mode='subscription',
        payment_method_types=['card'],
        line_items=[{'price': config['stripe_price_id'], 'quantity': 1}],
        success_url=settings.STRIPE_SUCCESS_URL,
        cancel_url=settings.STRIPE_CANCEL_URL,
        client_reference_id=str(request.user.id),
        customer_email=request.user.email or None,
        metadata={'user_id': str(request.user.id), 'plan': plan},
        subscription_data={'metadata': {'user_id': str(request.user.id), 'plan': plan}},
    )
    return Response({'id': session.id, 'url': session.url})


@api_view(['POST'])
@permission_classes([AllowAny])
def stripe_webhook(request):
    payload = request.body
    signature = request.META.get('HTTP_STRIPE_SIGNATURE')

    if not settings.STRIPE_SECRET_KEY or not settings.STRIPE_WEBHOOK_SECRET:
        return Response({'detail': 'Stripe webhook is not configured.'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

    stripe.api_key = settings.STRIPE_SECRET_KEY
    try:
        event = stripe.Webhook.construct_event(payload, signature, settings.STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.error.SignatureVerificationError):
        return Response(status=status.HTTP_400_BAD_REQUEST)

    event_type = event['type']
    data = event['data']['object']

    if event_type == 'checkout.session.completed':
        user_id = data.get('metadata', {}).get('user_id') or data.get('client_reference_id')
        plan = data.get('metadata', {}).get('plan') or UserSubscription.PLAN_PRO
        if user_id:
            subscription = UserSubscription.objects.get(user_id=user_id)
            subscription.provider_subscription_id = data.get('subscription') or ''
            apply_plan(subscription, plan, UserSubscription.STATUS_ACTIVE)

    if event_type in {'customer.subscription.updated', 'customer.subscription.deleted'}:
        provider_subscription_id = data.get('id')
        subscription = UserSubscription.objects.filter(provider_subscription_id=provider_subscription_id).first()
        if subscription:
            if event_type == 'customer.subscription.deleted':
                apply_plan(subscription, UserSubscription.PLAN_FREE, UserSubscription.STATUS_ACTIVE)
            else:
                items = data.get('items', {}).get('data', [])
                price_id = items[0].get('price', {}).get('id') if items else ''
                plan = data.get('metadata', {}).get('plan') or plan_from_price_id(price_id)
                status_value = data.get('status') or UserSubscription.STATUS_ACTIVE
                apply_plan(subscription, plan, status_value)

    return Response({'received': True})


@api_view(['POST'])
@permission_classes([AllowAny])
def upload_video(request):
    serializer = VideoUploadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    upload_user = request.user if request.user.is_authenticated else None
    video = serializer.save(user=upload_user)
    video_duration_seconds = get_video_duration_seconds(video)
    subscription = None
    if upload_user:
        subscription, _ = UserSubscription.objects.get_or_create(user=upload_user)

    supported_language = SupportedLanguage.objects.filter(code=video.language).first()
    UsageLog.objects.create(
        user=upload_user,
        subscription=subscription,
        video=video,
        language=supported_language,
        language_code=video.language,
        action=UsageLog.ACTION_UPLOAD,
        processing_seconds=video_duration_seconds,
        metadata={'duration_seconds': video_duration_seconds},
    )
    process_video_task.delay(str(video.id))

    return Response(
        {
            'video': VideoSerializer(video, context={'request': request}).data,
            'token': build_video_token(video),
            'status_url': request.build_absolute_uri(f'/api/v1/videos/{video.id}/status/'),
            'websocket_url': f'/ws/videos/{video.id}/progress/',
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated | VideoAccessPermission])
def video_status(request, video_id):
    video = get_object_or_404(Video, id=video_id)
    if not VideoAccessPermission().has_object_permission(request, None, video):
        return Response(status=status.HTTP_403_FORBIDDEN)
    video.mark_stale_as_failed(timeout_minutes=240)
    return Response(VideoSerializer(video, context={'request': request}).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def video_library(request):
    videos = Video.objects.filter(user=request.user).order_by('-uploaded_at').prefetch_related('subtitles')
    return Response(VideoSerializer(videos, many=True, context={'request': request}).data)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated | VideoAccessPermission])
def delete_video(request, video_id):
    video = get_object_or_404(Video, id=video_id)
    if not VideoAccessPermission().has_object_permission(request, None, video):
        return Response(status=status.HTTP_403_FORBIDDEN)
    video.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
