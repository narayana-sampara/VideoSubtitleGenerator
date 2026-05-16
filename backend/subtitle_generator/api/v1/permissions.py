from rest_framework.permissions import BasePermission


class VideoTokenPermission(BasePermission):
    """
    Allows access when the JWT contains a video_id claim matching the URL.
    """

    def has_permission(self, request, view):
        video_id = view.kwargs.get('video_id')
        if not video_id:
            return True
        token = getattr(request, 'auth', None)
        return bool(token and str(token.get('video_id')) == str(video_id))


class VideoAccessPermission(BasePermission):
    """
    Allows access with either a matching per-video JWT or the owning user's JWT.
    """

    def has_object_permission(self, request, view, obj):
        if request.user and request.user.is_authenticated and obj.user_id == request.user.id:
            return True

        token = getattr(request, 'auth', None)
        video_id = getattr(obj, 'id', None)
        return bool(token and video_id and str(token.get('video_id')) == str(video_id))
