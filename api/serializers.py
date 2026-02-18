from rest_framework import serializers
from django.contrib.auth import get_user_model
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

User = get_user_model()


# ==============================
# Video Serializer (YouTube Videos)
# ==============================
class VideoSerializer(serializers.ModelSerializer):
    likes_count = serializers.SerializerMethodField()
    dislikes_count = serializers.SerializerMethodField()
    liked_by_user = serializers.SerializerMethodField()
    disliked_by_user = serializers.SerializerMethodField()

    class Meta:
        model = Video
        fields = "__all__"

    def _get_content_type(self, obj):
        return ContentType.objects.get_for_model(obj)

    def get_likes_count(self, obj):
        ct = self._get_content_type(obj)
        return VideoReaction.objects.filter(content_type=ct, object_id=obj.id, is_like=True).count()

    def get_dislikes_count(self, obj):
        ct = self._get_content_type(obj)
        return VideoReaction.objects.filter(content_type=ct, object_id=obj.id, is_like=False).count()

    def get_liked_by_user(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            ct = self._get_content_type(obj)
            return VideoReaction.objects.filter(user=request.user, content_type=ct, object_id=obj.id, is_like=True).exists()
        return False

    def get_disliked_by_user(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            ct = self._get_content_type(obj)
            return VideoReaction.objects.filter(user=request.user, content_type=ct, object_id=obj.id, is_like=False).exists()
        return False


# ==============================
# Short Serializer
# ==============================
class ShortSerializer(serializers.ModelSerializer):
    likes_count = serializers.SerializerMethodField()
    dislikes_count = serializers.SerializerMethodField()
    liked_by_user = serializers.SerializerMethodField()
    disliked_by_user = serializers.SerializerMethodField()

    class Meta:
        model = Short
        fields = "__all__"

    def _get_content_type(self, obj):
        return ContentType.objects.get_for_model(obj)

    def get_likes_count(self, obj):
        ct = self._get_content_type(obj)
        return VideoReaction.objects.filter(content_type=ct, object_id=obj.id, is_like=True).count()

    def get_dislikes_count(self, obj):
        ct = self._get_content_type(obj)
        return VideoReaction.objects.filter(content_type=ct, object_id=obj.id, is_like=False).count()

    def get_liked_by_user(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            ct = self._get_content_type(obj)
            return VideoReaction.objects.filter(user=request.user, content_type=ct, object_id=obj.id, is_like=True).exists()
        return False

    def get_disliked_by_user(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            ct = self._get_content_type(obj)
            return VideoReaction.objects.filter(user=request.user, content_type=ct, object_id=obj.id, is_like=False).exists()
        return False


# ==============================
# Notification Serializer
# ==============================
class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = "__all__"


# ==============================
# Profile Serializer
# ==============================
class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Profile
        fields = ["username", "email", "bio", "avatar"]


# ==============================
# UploadedVideo Serializer
# ==============================
class UploadedVideoSerializer(serializers.ModelSerializer):
    uploaded_by = serializers.CharField(source="user.username", read_only=True)
    likes_count = serializers.SerializerMethodField()
    dislikes_count = serializers.SerializerMethodField()
    liked_by_user = serializers.SerializerMethodField()
    disliked_by_user = serializers.SerializerMethodField()
    views_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = UploadedVideo
        fields = [
            "id",
            "uploaded_by",
            "title",
            "video_link",
            "thumbnail",
            "created_at",
            "likes_count",
            "dislikes_count",
            "liked_by_user",
            "disliked_by_user",
            "views_count",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "uploaded_by",
            "likes_count",
            "dislikes_count",
            "liked_by_user",
            "disliked_by_user",
            "views_count",
        ]

    def _get_content_type(self):
        return ContentType.objects.get_for_model(UploadedVideo)

    def get_likes_count(self, obj):
        ct = self._get_content_type()
        return VideoReaction.objects.filter(content_type=ct, object_id=obj.id, is_like=True).count()

    def get_dislikes_count(self, obj):
        ct = self._get_content_type()
        return VideoReaction.objects.filter(content_type=ct, object_id=obj.id, is_like=False).count()

    def get_liked_by_user(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            ct = self._get_content_type()
            return VideoReaction.objects.filter(user=request.user, content_type=ct, object_id=obj.id, is_like=True).exists()
        return False

    def get_disliked_by_user(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            ct = self._get_content_type()
            return VideoReaction.objects.filter(user=request.user, content_type=ct, object_id=obj.id, is_like=False).exists()
        return False


# ==============================
# VideoView Serializer
# ==============================
class VideoViewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = VideoView
        fields = [
            "username",
            "views_count",
            "last_viewed_at",
        ]


# ==============================
# User View History Serializer
# ==============================
class UserViewHistorySerializer(serializers.ModelSerializer):
    video_title = serializers.CharField(source="video.title", read_only=True)
    video_thumbnail = serializers.ImageField(source="video.thumbnail", read_only=True)
    uploaded_by = serializers.CharField(source="video.user.username", read_only=True)

    class Meta:
        model = VideoView
        fields = [
            "video_title",
            "video_thumbnail",
            "uploaded_by",
            "views_count",
            "last_viewed_at",
        ]
