from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey


User = get_user_model()


# -------- Video Model (YouTube Videos) --------
class Video(models.Model):
    id = models.CharField(max_length=50, primary_key=True)  # YouTube video ID
    title = models.CharField(max_length=200)
    channel = models.CharField(max_length=100)
    views = models.CharField(max_length=50)     # "22M views"
    time = models.CharField(max_length=50)      # "11 years ago"
    duration = models.CharField(max_length=20, default="00:00")  # "10:35"
    
    def likes_count(self):
        ct = ContentType.objects.get_for_model(self)
        return VideoReaction.objects.filter(content_type=ct, object_id=self.id, is_like=True).count()

    def dislikes_count(self):
        ct = ContentType.objects.get_for_model(self)
        return VideoReaction.objects.filter(content_type=ct, object_id=self.id, is_like=False).count()
    
    def __str__(self):
        return self.title


# -------- Uploaded Video Model (USER UPLOAD) --------
class UploadedVideo(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="uploaded_videos"
    )
    title = models.CharField(max_length=255)
    video_link = models.FileField(upload_to='videos/')
    thumbnail = models.ImageField(upload_to="thumbnails/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # cached views counter (NOT source of truth)
    views_count = models.PositiveIntegerField(default=0)

    def likes_count(self):
        return VideoReaction.objects.filter(
            content_type=ContentType.objects.get_for_model(UploadedVideo),
            object_id=self.id,
            is_like=True
        ).count()

    def dislikes_count(self):
        return VideoReaction.objects.filter(
            content_type=ContentType.objects.get_for_model(UploadedVideo),
            object_id=self.id,
            is_like=False
        ).count()

    def __str__(self):
        return self.title


# -------- Video View Model (SOURCE OF TRUTH) --------
class VideoView(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="video_views"
    )
    video = models.ForeignKey(
        UploadedVideo,
        on_delete=models.CASCADE,
        related_name="view_records"
    )
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    last_viewed_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'video')
        ordering = ['-last_viewed_at']
        indexes = [
            models.Index(fields=['video']),
            models.Index(fields=['user']),
        ]

    def __str__(self):
        return f"{self.user.username} viewed {self.video.title} ({self.views_count}) times"


# -------- Short Model --------
class Short(models.Model):
    id = models.CharField(max_length=50, primary_key=True)  # YouTube short ID
    title = models.CharField(max_length=200)
    
    def likes_count(self):
        ct = ContentType.objects.get_for_model(self)
        return VideoReaction.objects.filter(content_type=ct, object_id=self.id, is_like=True).count()

    def dislikes_count(self):
        ct = ContentType.objects.get_for_model(self)
        return VideoReaction.objects.filter(content_type=ct, object_id=self.id, is_like=False).count()
    
    def __str__(self):
        return self.title


# -------- Generic Video Reaction Model (Like / Dislike) --------
class VideoReaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    # Generic relation
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, default=0)
    object_id = models.CharField(max_length=50, default=0)
    content_object = GenericForeignKey('content_type', 'object_id')

    is_like = models.BooleanField()  # True = Like, False = Dislike
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'content_type', 'object_id')

    def __str__(self):
        reaction_type = "Like" if self.is_like else "Dislike"
        return f"{self.user.username} - {reaction_type}"


# -------- Notification Model --------
class Notification(models.Model):
    id = models.AutoField(primary_key=True)
    text = models.CharField(max_length=300)
    img = models.URLField()
    time = models.CharField(max_length=50)  # "1 day ago"

    def __str__(self):
        return self.text


# -------- Profile Model --------
class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to="avatars/", default="avatars/default.png")

    def __str__(self):
        return self.user.username
