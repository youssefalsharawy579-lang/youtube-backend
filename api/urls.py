from django.urls import path
from .views import (
    VideoListAPIView,
    ShortListAPIView,
    NotificationListAPIView,
    ProfileView,
    PublicProfileAPIView,
    UploadedVideoListCreateAPIView,
    UploadedVideoDeleteAPIView,
    UserUploadedVideosAPIView,
    UploadedVideoPlayAPIView,
    UploadedVideoViewsListAPIView,
    UploadedVideoResetViewsAPIView,
    UserHistoryAPIView,
    GenericReactAPIView,
)

urlpatterns = [
    # ==============================
    # YouTube Videos API
    # ==============================
    path("videos/", VideoListAPIView.as_view(), name="videos-list"),

    # ==============================
    # Shorts API
    # ==============================
    path("shorts/", ShortListAPIView.as_view(), name="shorts-list"),

    # ==============================
    # Notifications API
    # ==============================
    path("notifications/", NotificationListAPIView.as_view(), name="notifications-list"),

    # ==============================
    # Profile APIs
    # ==============================
    path("profile/", ProfileView.as_view(), name="my-profile"),
    path("profile/<str:username>/", PublicProfileAPIView.as_view(), name="public-profile"),

    # ==============================
    # Uploaded Videos (Create + List)
    # ==============================
    path("uploaded-videos/", UploadedVideoListCreateAPIView.as_view(), name="uploaded-videos"),
    path("uploaded-videos/<int:pk>/", UploadedVideoDeleteAPIView.as_view(), name="uploaded-video-delete"),

    # ==============================
    # Public Uploaded Videos for User
    # ==============================
    path(
        "users/<str:username>/videos/",
        UserUploadedVideosAPIView.as_view(),
        name="user-uploaded-videos"
    ),

    # ==============================
    # Like / Dislike (GENERIC)
    # Supports UploadedVideo, Video (YouTube), Short
    # ==============================
    path(
        "react/",
        GenericReactAPIView.as_view(),
        name="generic-react"
    ),

    # ==============================
    #  Play Uploaded Video (Views)
    # ==============================
    path(
        "uploaded-videos/<int:video_id>/play/",
        UploadedVideoPlayAPIView.as_view(),
        name="uploaded-video-play"
    ),

    # ==============================
    # Viewers List
    # ==============================
    path(
        "uploaded-videos/<int:video_id>/views/",
        UploadedVideoViewsListAPIView.as_view(),
        name="uploaded-video-views"
    ),

    # ==============================
    # Reset Views
    # ==============================
    path(
        "uploaded-videos/<int:video_id>/reset-views/",
        UploadedVideoResetViewsAPIView.as_view(),
        name="uploaded-video-reset-views"
    ),

    # ==============================
    # History Page
    # ==============================
    path(
        "history/",
        UserHistoryAPIView.as_view(),
        name="user-history"
    ),
]
