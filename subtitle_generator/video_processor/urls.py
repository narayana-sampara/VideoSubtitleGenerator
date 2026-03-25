from django.urls import path
from . import views

app_name = 'video_processor'

urlpatterns = [
    path('upload/', views.upload_video, name='upload_video'),
    path('video/<uuid:video_id>/', views.video_status, name='video_status'),
    path('library/', views.processed_videos_list, name='video_library'),
    path('delete/<uuid:video_id>/', views.delete_video, name='delete_video'),
]
