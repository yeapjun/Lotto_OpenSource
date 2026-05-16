from django.core.management.base import BaseCommand

from lotto.models import LottoDraw


class Command(BaseCommand):
    help = '초기 회차 데이터(draw_number=1)를 생성합니다.'

    def handle(self, *args, **options):
        if LottoDraw.objects.filter(draw_number=1).exists():
            self.stdout.write(self.style.WARNING('1회차 데이터가 이미 존재합니다.'))
            return

        LottoDraw.objects.create(
            draw_number=1,
            numbers=[],
            bonus_number=0,
            is_drawn=False,
        )
        self.stdout.write(self.style.SUCCESS('1회차 데이터를 생성했습니다.'))
