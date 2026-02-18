from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db.models import Sum

from .models import VideoView, UploadedVideo


def recalculate_video_views(video: UploadedVideo):
    """
    Recalculate total views for a video from VideoView table
    and update cached views_count on UploadedVideo
    """
    total_views = (
        VideoView.objects
        .filter(video=video)
        .aggregate(total=Sum('views_count'))
        .get('total') or 0
    )

    video.views_count = total_views
    video.save(update_fields=['views_count'])


# -------- SIGNALS --------

@receiver(post_save, sender=VideoView)
def update_video_views_on_save(sender, instance, created, **kwargs):
    """
    Triggered when:
    - new VideoView is created
    - existing VideoView views_count is updated
    """
    recalculate_video_views(instance.video)


@receiver(post_delete, sender=VideoView)
def update_video_views_on_delete(sender, instance, **kwargs):
    """
    Triggered when a VideoView record is deleted
    """
    recalculate_video_views(instance.video)
