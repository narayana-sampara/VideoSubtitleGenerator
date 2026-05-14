from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from api.v1 import views

urlpatterns = [
    path('auth/signup/', views.signup, name='api_auth_signup'),
    path('auth/login/', views.login, name='api_auth_login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='api_auth_refresh'),
    path('auth/me/', views.me, name='api_auth_me'),
    path('auth/logout/', views.logout, name='api_auth_logout'),
    path('languages/', views.supported_languages, name='api_supported_languages'),
    path('subscriptions/plans/', views.subscription_plans, name='api_subscription_plans'),
    path('subscriptions/me/', views.subscription_detail, name='api_subscription_detail'),
    path('subscriptions/checkout/', views.create_checkout_session, name='api_subscription_checkout'),
    path('usage/', views.usage_summary, name='api_usage_summary'),
    path('usage/logs/', views.usage_logs, name='api_usage_logs'),
    path('webhooks/stripe/', views.stripe_webhook, name='api_stripe_webhook'),
    path('videos/upload/', views.upload_video, name='api_video_upload'),
    path('videos/<uuid:video_id>/status/', views.video_status, name='api_video_status'),
    path('videos/<uuid:video_id>/', views.delete_video, name='api_video_delete'),
    path('videos/', views.video_library, name='api_video_library'),
]
