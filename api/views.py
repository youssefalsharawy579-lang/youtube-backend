from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.pagination import PageNumberPagination

from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.db import models
from django.db.models import F
from django.utils import timezone
from datetime import timedelta
from django.contrib.contenttypes.models import ContentType

from .models import (
    Video,
    Short,
    Notification,
    Profile,
    UploadedVideo,
    VideoReaction,
    VideoView,
)

from .serializers import (
    VideoSerializer,
    ShortSerializer,
    NotificationSerializer,
    ProfileSerializer,
    UploadedVideoSerializer,
)

User = get_user_model()


# ==============================
# PAGINATION
# ==============================
class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50


# ==============================
# Home Page (YouTube Videos)
# ==============================
class VideoListAPIView(generics.ListAPIView):
    queryset = Video.objects.all().order_by("-id")
    serializer_class = VideoSerializer
    pagination_class = StandardResultsSetPagination

    def get_serializer_context(self):
        return {"request": self.request}


# ==============================
# Shorts
# ==============================
class ShortListAPIView(generics.ListAPIView):
    queryset = Short.objects.all().order_by("-id")
    serializer_class = ShortSerializer
    pagination_class = StandardResultsSetPagination

    def get_serializer_context(self):
        return {"request": self.request}


# ==============================
# Notifications
# ==============================
class NotificationListAPIView(generics.ListAPIView):
    queryset = Notification.objects.all().order_by("-id")
    serializer_class = NotificationSerializer
    pagination_class = StandardResultsSetPagination


# ==============================
# Private Profile
# ==============================
class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        return Response(ProfileSerializer(profile).data)

    def put(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        serializer = ProfileSerializer(profile, request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


# ==============================
# Public Profile
# ==============================
class PublicProfileAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, username):
        user = get_object_or_404(User, username=username)
        profile, _ = Profile.objects.get_or_create(user=user)
        return Response(ProfileSerializer(profile).data)


# ==============================
# Uploaded Videos (Create + List)
# ==============================
class UploadedVideoListCreateAPIView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UploadedVideoSerializer
    parser_classes = [MultiPartParser, FormParser]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        qs = UploadedVideo.objects.all().order_by("-created_at")
        if self.request.query_params.get("user_only") == "true":
            qs = qs.filter(user=self.request.user)
        return qs

    def get_serializer_context(self):
        return {"request": self.request}

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# ==============================
# Delete Uploaded Video
# ==============================
class UploadedVideoDeleteAPIView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UploadedVideoSerializer

    def get_queryset(self):
        return UploadedVideo.objects.filter(user=self.request.user)


# ==============================
# User Uploaded Videos (Public)
# ==============================
class UserUploadedVideosAPIView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = UploadedVideoSerializer
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        user = get_object_or_404(User, username=self.kwargs["username"])
        return UploadedVideo.objects.filter(user=user).order_by("-created_at")

    def get_serializer_context(self):
        return {"request": self.request}

# ==============================
# GENERIC LIKE / DISLIKE (ALL TYPES)
# ==============================
class GenericReactAPIView(APIView):
    permission_classes = [IsAuthenticated]

    MODEL_MAP = {
        "uploadedvideo": UploadedVideo,
        "video": Video,
        "short": Short,
    }

    def post(self, request):
        content_type_name = request.data.get("content_type")
        object_id = request.data.get("object_id")
        action = request.data.get("action")

        if content_type_name not in self.MODEL_MAP:
            return Response(
                {"detail": "Invalid content_type"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if action not in ["like", "dislike"]:
            return Response(
                {"detail": "Invalid action"},
                status=status.HTTP_400_BAD_REQUEST
            )

        model = self.MODEL_MAP[content_type_name]
        obj = get_object_or_404(model, id=object_id)
        content_type = ContentType.objects.get_for_model(model)

        reaction, created = VideoReaction.objects.get_or_create(
            user=request.user,
            content_type=content_type,
            object_id=obj.id,
            defaults={"is_like": action == "like"}
        )

        if not created:
            if reaction.is_like == (action == "like"):
                reaction.delete()
            else:
                reaction.is_like = action == "like"
                reaction.save()

        likes_count = VideoReaction.objects.filter(
            content_type=content_type,
            object_id=obj.id,
            is_like=True
        ).count()

        dislikes_count = VideoReaction.objects.filter(
            content_type=content_type,
            object_id=obj.id,
            is_like=False
        ).count()

        user_reaction = None
        if VideoReaction.objects.filter(
            user=request.user,
            content_type=content_type,
            object_id=obj.id,
            is_like=True
        ).exists():
            user_reaction = "like"
        elif VideoReaction.objects.filter(
            user=request.user,
            content_type=content_type,
            object_id=obj.id,
            is_like=False
        ).exists():
            user_reaction = "dislike"

        return Response({
            "likes_count": likes_count,
            "dislikes_count": dislikes_count,
            "user_reaction": user_reaction,
        })


# ==============================
#  Play Uploaded Video (Views)
# ==============================
class UploadedVideoPlayAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, video_id):
        video = get_object_or_404(UploadedVideo, id=video_id)

        view, created = VideoView.objects.get_or_create(
            user=request.user,
            video=video,
            defaults={"views_count": 1}
        )

        if not created:
            VideoView.objects.filter(pk=view.pk).update(
                views_count=F("views_count") + 1,
                last_viewed_at=timezone.now()
            )

        total_views = VideoView.objects.filter(video=video).aggregate(
            total=models.Sum("views_count")
        )["total"] or 0

        UploadedVideo.objects.filter(pk=video.pk).update(
            views_count=total_views
        )

        view.refresh_from_db()

        return Response({
            "video_id": video.id,
            "total_views": total_views,
            "your_views": view.views_count,
        })


# ==============================
# Viewers List
# ==============================
class UploadedVideoViewsListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, video_id):
        video = get_object_or_404(UploadedVideo, id=video_id)
        views = VideoView.objects.filter(video=video).select_related("user")

        return Response([
            {
                "username": v.user.username,
                "views_count": v.views_count,
                "last_viewed_at": v.last_viewed_at,
            }
            for v in views
        ])


# ==============================
# Reset Views
# ==============================
class UploadedVideoResetViewsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, video_id):
        video = get_object_or_404(UploadedVideo, id=video_id)

        VideoView.objects.filter(video=video).update(views_count=0)
        video.views_count = 0
        video.save(update_fields=["views_count"])

        return Response({
            "detail": "Views reset successfully",
            "total_views": 0,
        })


# ==============================
# History Page
# ==============================
class UserHistoryAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        seven_days_ago = timezone.now() - timedelta(days=7)

        views = VideoView.objects.filter(
            user=request.user,
            last_viewed_at__gte=seven_days_ago
        ).select_related("video", "video__user").order_by("-last_viewed_at")

        history = {}
        for v in views:
            history[v.video.id] = {
                "video_id": v.video.id,
                "title": v.video.title,
                "thumbnail": v.video.thumbnail.url if v.video.thumbnail else None,
                "video_link": v.video.video_link.url,
                "uploaded_by": v.video.user.username,
                "views_count": v.views_count,
                "last_viewed_at": v.last_viewed_at,
            }

        return Response(
            sorted(history.values(), key=lambda x: x["last_viewed_at"], reverse=True)
        )
