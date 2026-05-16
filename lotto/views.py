import random
from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import LottoDraw, LottoTicket, User


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.user_type != 'admin':
            return HttpResponseForbidden('관리자만 접근할 수 있습니다.')
        return view_func(request, *args, **kwargs)
    return wrapper


def _get_current_draw():
    return LottoDraw.objects.filter(is_drawn=False).order_by('draw_number').first()


# ── 인증 ──────────────────────────────────────────────────────────────────────

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        user_type = request.POST.get('user_type', 'user')

        error = None
        if not username:
            error = '아이디를 입력해 주세요.'
        elif User.objects.filter(username=username).exists():
            error = '이미 사용 중인 아이디입니다.'
        elif password1 != password2:
            error = '비밀번호가 일치하지 않습니다.'
        elif len(password1) < 8:
            error = '비밀번호는 8자 이상이어야 합니다.'
        elif user_type not in ('user', 'admin'):
            error = '잘못된 회원 유형입니다.'

        if error:
            return render(request, 'lotto/register.html', {'error': error})

        user = User.objects.create_user(username=username, password=password1)
        user.user_type = user_type
        user.save()
        login(request, user)
        return redirect('my_tickets')

    return render(request, 'lotto/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('my_tickets')
        return render(request, 'lotto/login.html', {'error': '아이디 또는 비밀번호가 틀렸습니다.'})
    return render(request, 'lotto/login.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


# ── 일반 사용자 ────────────────────────────────────────────────────────────────

@login_required
def buy_manual(request):
    current_draw = _get_current_draw()
    if request.method == 'POST':
        if not current_draw:
            messages.error(request, '현재 진행 중인 회차가 없습니다.')
            return redirect('buy_manual')

        raw = request.POST.get('numbers', '')
        try:
            numbers = [int(n.strip()) for n in raw.replace(',', ' ').split() if n.strip()]
        except ValueError:
            messages.error(request, '숫자만 입력해 주세요.')
            return render(request, 'lotto/buy_manual.html', {'draw': current_draw})

        error = None
        if len(numbers) != 6:
            error = '숫자 6개를 입력해 주세요.'
        elif len(set(numbers)) != 6:
            error = '중복된 번호가 있습니다.'
        elif any(n < 1 or n > 45 for n in numbers):
            error = '번호는 1~45 사이여야 합니다.'

        if error:
            messages.error(request, error)
            return render(request, 'lotto/buy_manual.html', {'draw': current_draw})

        LottoTicket.objects.create(
            user=request.user,
            draw=current_draw,
            numbers=sorted(numbers),
            is_auto=False,
        )
        messages.success(request, f'{current_draw.draw_number}회차 수동 구매 완료: {sorted(numbers)}')
        return redirect('my_tickets')

    return render(request, 'lotto/buy_manual.html', {'draw': current_draw})


@login_required
def buy_auto(request):
    if request.method == 'POST':
        current_draw = _get_current_draw()
        if not current_draw:
            messages.error(request, '현재 진행 중인 회차가 없습니다.')
            return redirect('my_tickets')

        numbers = sorted(random.sample(range(1, 46), 6))
        LottoTicket.objects.create(
            user=request.user,
            draw=current_draw,
            numbers=numbers,
            is_auto=True,
        )
        messages.success(request, f'{current_draw.draw_number}회차 자동 구매 완료: {numbers}')
        return redirect('my_tickets')

    return redirect('my_tickets')


@login_required
def my_tickets(request):
    tickets = (
        LottoTicket.objects
        .filter(user=request.user)
        .select_related('draw')
        .order_by('-purchased_at')
    )
    ticket_data = [
        {'ticket': t, 'rank': t.get_rank() if t.draw.is_drawn else None}
        for t in tickets
    ]
    return render(request, 'lotto/my_tickets.html', {
        'ticket_data': ticket_data,
        'current_draw': _get_current_draw(),
    })


# ── 관리자 ─────────────────────────────────────────────────────────────────────

@admin_required
def admin_tickets(request):
    tickets = (
        LottoTicket.objects
        .select_related('user', 'draw')
        .order_by('-draw__draw_number', '-purchased_at')
    )
    ticket_data = [
        {'ticket': t, 'rank': t.get_rank() if t.draw.is_drawn else None}
        for t in tickets
    ]
    return render(request, 'lotto/admin_tickets.html', {'ticket_data': ticket_data})


@admin_required
def draw_lottery(request):
    if request.method == 'POST':
        current_draw = _get_current_draw()
        if not current_draw:
            messages.error(request, '추첨할 회차가 없습니다.')
            return redirect('draw_lottery')

        winning = random.sample(range(1, 46), 6)
        remaining = [n for n in range(1, 46) if n not in winning]
        bonus = random.choice(remaining)

        current_draw.numbers = sorted(winning)
        current_draw.bonus_number = bonus
        current_draw.is_drawn = True
        current_draw.drawn_at = timezone.now()
        current_draw.save()

        LottoDraw.objects.create(
            draw_number=current_draw.draw_number + 1,
            numbers=[],
            bonus_number=0,
            is_drawn=False,
        )
        messages.success(
            request,
            f'{current_draw.draw_number}회차 추첨 완료 — '
            f'당첨번호: {sorted(winning)}, 보너스: {bonus}'
        )
        return redirect('draw_lottery')

    current_draw = _get_current_draw()
    return render(request, 'lotto/draw.html', {'current_draw': current_draw})


@admin_required
def winners(request):
    draws = LottoDraw.objects.filter(is_drawn=True).order_by('-draw_number')
    selected_draw = None
    winner_data = []

    draw_number = request.GET.get('draw_number')
    if draw_number:
        selected_draw = get_object_or_404(LottoDraw, draw_number=draw_number, is_drawn=True)
        tickets = (
            LottoTicket.objects
            .filter(draw=selected_draw)
            .select_related('user')
        )
        for t in tickets:
            rank = t.get_rank()
            if rank is not None:
                winner_data.append({'ticket': t, 'rank': rank})
        winner_data.sort(key=lambda x: x['rank'])

    return render(request, 'lotto/winners.html', {
        'draws': draws,
        'selected_draw': selected_draw,
        'winner_data': winner_data,
    })
