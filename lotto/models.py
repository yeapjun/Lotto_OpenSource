from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class UserType(models.TextChoices):
        USER = 'user', '일반'
        ADMIN = 'admin', '관리자'

    user_type = models.CharField(
        max_length=10,
        choices=UserType.choices,
        default=UserType.USER,
    )

    def __str__(self):
        return f'{self.username} ({self.get_user_type_display()})'


class LottoDraw(models.Model):
    draw_number = models.PositiveIntegerField(unique=True)
    numbers = models.JSONField()
    bonus_number = models.IntegerField()
    drawn_at = models.DateTimeField(null=True, blank=True)
    is_drawn = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.draw_number}회차'


class LottoTicket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tickets')
    draw = models.ForeignKey(LottoDraw, on_delete=models.CASCADE, related_name='tickets')
    numbers = models.JSONField()
    is_auto = models.BooleanField()
    purchased_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        mode = '자동' if self.is_auto else '수동'
        return f'{self.user.username} / {self.draw.draw_number}회차 / {mode}'

    def get_rank(self):
        if not self.draw.is_drawn:
            return None

        my_numbers = set(self.numbers)
        winning_numbers = set(self.draw.numbers)
        bonus = self.draw.bonus_number

        matched = len(my_numbers & winning_numbers)
        bonus_matched = bonus in my_numbers

        if matched == 6:
            return 1
        if matched == 5 and bonus_matched:
            return 2
        if matched == 5:
            return 3
        if matched == 4:
            return 4
        if matched == 3:
            return 5
        return None
