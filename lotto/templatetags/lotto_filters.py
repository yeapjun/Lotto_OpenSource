from django import template
from django.utils.html import mark_safe

register = template.Library()


def _ball_class(n):
    if 1 <= n <= 10:
        return 'ball-yellow'
    elif 11 <= n <= 20:
        return 'ball-blue'
    elif 21 <= n <= 30:
        return 'ball-red'
    elif 31 <= n <= 40:
        return 'ball-gray'
    else:
        return 'ball-green'


@register.filter
def format_numbers(numbers):
    """정수 리스트 → 색깔 볼 HTML"""
    if not numbers:
        return mark_safe('<span style="color:#aaa">-</span>')
    balls = [
        f'<span class="ball {_ball_class(n)}">{n}</span>'
        for n in numbers
    ]
    return mark_safe(''.join(balls))


@register.filter
def format_bonus(n):
    """보너스 번호 → 볼 + 별 표시"""
    if not n:
        return mark_safe('')
    cls = _ball_class(n)
    return mark_safe(f'<span class="ball {cls} ball-bonus">{n}</span>')


@register.filter
def rank_label(rank):
    if rank is None:
        return '낙첨'
    return f'{rank}등'


@register.filter
def rank_class(rank):
    if rank is None:
        return 'rank-none'
    return f'rank-{rank}'
