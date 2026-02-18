from django.core.management.base import BaseCommand
from api.models import Video, Short, Notification

class Command(BaseCommand):
    help = 'Seed initial videos, shorts, notifications with correct durations'

    def handle(self, *args, **kwargs):
        # ---- Videos ----
        videos_data = [
            {"id":"aqz-KE-bpKQ","title":"Big Buck Bunny 60fps 4K","channel":"Nature Channel","views":"22M views","time":"11 years ago","duration":"10:35"},
            {"id":"2OEL4P1Rz04","title":"The Hidden Valley","channel":"Music Channel","views":"48M views","time":"6 years ago","duration":"3:01:08"},
            {"id":"Zi_XLOBDo_Y","title":"Michael Jackson - Billie Jean","channel":"Tech Channel","views":"2,008,683,978 views","time":"16 years ago","duration":"4:55"},
            {"id":"1w8Z0UOXVaY","title":"STAR WARS: A Bad Lip Reading","channel":"Space Channel","views":"23M views","time":"10 years ago","duration":"7:28"},
            {"id":"9bZkp7q19f0","title":"PSY - GANGNAM STYLE(강남스타일) M/V","channel":"Cars Channel","views":"5,815,970,883 views","time":"13 years ago","duration":"4:12"},
            {"id":"KVZ-P-ZI6W4","title":"React.js Conf 2015 Keynote - Introducing React Native","channel":"Food Channel","views":"313K views","time":"10 years ago","duration":"31:46"},
            {"id":"ZXsQAXx_ao0","title":'Shia LaBeouf "Just Do It" Motivational Speech',"channel":"Motivation Channel","views":"52M views","time":"10 years ago","duration":"1:04"},
            {"id":"dQw4w9WgXcQ","title":"Rick Astley - Never Gonna Give You Up (Official Video) (4K Remaster)","channel":"Rick Astley","views":"1.7B views","time":"16 years ago","duration":"3:33"},
            {"id":"3JZ_D3ELwOQ","title":"Flexin' On Ya (2014)","channel":"FailArmy","views":"4.5M views","time":"11 years ago","duration":"4:13"},
            {"id":"1La4QzGeaaQ","title":"Peru 8K HDR 60FPS (FUHD)","channel":"Nature Channel","views":"63M views","time":"8 years ago","duration":"5:37"},
        ]

        for v in videos_data:
            Video.objects.update_or_create(
                id=v['id'],
                defaults={
                    "title": v['title'],
                    "channel": v['channel'],
                    "views": v['views'],
                    "time": v['time'],
                    "duration": v['duration'],
                }
            )

        # ---- Shorts ----
        shorts_data = [
            {"id":"pKbnD95Od-w","title":"Short 1"},
            {"id":"6-Uh8StJIVU","title":"Short 2"},
            {"id":"OMtrdMSjBtE","title":"Short 3"},
            {"id":"5S1dR_y8VLY","title":"Short 4"},
        ]
        for s in shorts_data:
            Short.objects.update_or_create(id=s['id'], defaults=s)

        # ---- Notifications ----
        notifications_data = [
            {"id":1,"text":"Ali uploaded a new video","img":"https://picsum.photos/seed/1/50/50","time":"1 day ago"},
            {"id":2,"text":"New Series uploaded","img":"https://picsum.photos/seed/2/50/50","time":"3 days ago"},
        ]
        for n in notifications_data:
            Notification.objects.update_or_create(id=n['id'], defaults=n)

        self.stdout.write(self.style.SUCCESS('Seeded all videos, shorts, notifications successfully with correct durations!'))
