import random
from datetime import datetime

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import LottoDraw, LottoTicket


# ──────────────────────────────────────────────
# 공통 헬퍼
# ──────────────────────────────────────────────

def get_current_round():
    """현재 진행 중인 회차(미추첨)를 반환. 없으면 새로 생성."""
    draw = LottoDraw.objects.filter(is_drawn=False).order_by("round_number").first()
    if not draw:
        last = LottoDraw.objects.order_by("-round_number").first()
        next_round = (last.round_number + 1) if last else 1
        draw = LottoDraw.objects.create(round_number=next_round)
    return draw


def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


# ──────────────────────────────────────────────
# 사용자 뷰
# ──────────────────────────────────────────────

def home(request):
    current_draw = get_current_round()
    return render(request, "lotto/home.html", {"current_draw": current_draw})


def purchase(request):
    current_draw = get_current_round()
    return render(request, "lotto/purchase.html", {"current_draw": current_draw})


def manual(request):
    current_draw = get_current_round()
    error = None

    if request.method == "POST":
        raw = request.POST.getlist("numbers")
        try:
            numbers = sorted([int(n) for n in raw])
        except (ValueError, TypeError):
            error = "올바른 번호를 선택해주세요."
            return render(request, "lotto/manual.html", {"current_draw": current_draw, "error": error})

        if len(numbers) != 6:
            error = "6개의 번호를 선택해야 합니다."
        elif len(set(numbers)) != 6:
            error = "중복된 번호가 있습니다."
        elif any(n < 1 or n > 45 for n in numbers):
            error = "번호는 1~45 사이여야 합니다."
        else:
            ticket = LottoTicket.objects.create(
                numbers=numbers,
                is_manual=True,
                draw=current_draw,
            )
            return redirect("result", ticket_id=ticket.ticket_id)

    return render(request, "lotto/manual.html", {"current_draw": current_draw, "error": error})


def auto(request):
    current_draw = get_current_round()

    if request.method == "POST":
        numbers = sorted(random.sample(range(1, 46), 6))
        ticket = LottoTicket.objects.create(
            numbers=numbers,
            is_manual=False,
            draw=current_draw,
        )
        return redirect("result", ticket_id=ticket.ticket_id)

    return render(request, "lotto/auto.html", {"current_draw": current_draw})


def result(request, ticket_id):
    ticket = get_object_or_404(LottoTicket, ticket_id=ticket_id)
    rank = ticket.calculate_rank()
    return render(request, "lotto/result.html", {"ticket": ticket, "rank": rank})


def check(request):
    ticket = None
    error = None
    rank = None

    if request.method == "POST":
        ticket_id_str = request.POST.get("ticket_id", "").strip()
        try:
            ticket = LottoTicket.objects.get(ticket_id=ticket_id_str)
            rank = ticket.calculate_rank()
        except (LottoTicket.DoesNotExist, ValueError):
            error = "존재하지 않는 티켓 번호입니다."

    return render(request, "lotto/check.html", {"ticket": ticket, "error": error, "rank": rank})


# ──────────────────────────────────────────────
# 관리자 뷰
# ──────────────────────────────────────────────

def admin_login(request):
    if is_admin(request.user):
        return redirect("admin_dashboard")

    error = None
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user and is_admin(user):
            login(request, user)
            return redirect("admin_dashboard")
        else:
            error = "아이디 또는 비밀번호가 올바르지 않습니다."

    return render(request, "lotto/admin_login.html", {"error": error})


def admin_logout(request):
    logout(request)
    return redirect("home")


@user_passes_test(is_admin)
def admin_dashboard(request):
    total_tickets = LottoTicket.objects.count()
    total_draws = LottoDraw.objects.filter(is_drawn=True).count()
    current_draw = get_current_round()
    recent_draws = LottoDraw.objects.filter(is_drawn=True)[:5]
    return render(request, "lotto/admin_dashboard.html", {
        "total_tickets": total_tickets,
        "total_draws": total_draws,
        "current_draw": current_draw,
        "recent_draws": recent_draws,
    })


@user_passes_test(is_admin)
def admin_sales(request):
    tickets = LottoTicket.objects.select_related("draw").all()
    return render(request, "lotto/admin_sales.html", {"tickets": tickets})


@user_passes_test(is_admin)
def admin_draw(request):
    current_draw = get_current_round()
    message = None
    error = None

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "draw_auto":
            # 자동 추첨
            all_numbers = random.sample(range(1, 46), 7)
            winning = sorted(all_numbers[:6])
            bonus = all_numbers[6]

            current_draw.winning_numbers = winning
            current_draw.bonus_number = bonus
            current_draw.is_drawn = True
            current_draw.draw_date = timezone.now()
            current_draw.save()

            # 모든 티켓 등수 갱신
            for ticket in current_draw.tickets.all():
                ticket.rank = ticket.calculate_rank()
                ticket.save()

            # 다음 회차 자동 생성
            LottoDraw.objects.create(round_number=current_draw.round_number + 1)
            message = f"제{current_draw.round_number}회 추첨 완료! 당첨 번호: {winning} + 보너스: {bonus}"
            current_draw = get_current_round()

        elif action == "draw_manual":
            # 수동 추첨
            raw = request.POST.getlist("winning_numbers")
            bonus_raw = request.POST.get("bonus_number", "")
            try:
                winning = sorted([int(n) for n in raw])
                bonus = int(bonus_raw)
            except (ValueError, TypeError):
                error = "올바른 번호를 입력해주세요."
                return render(request, "lotto/admin_draw.html", {
                    "current_draw": current_draw, "error": error
                })

            if len(winning) != 6 or len(set(winning)) != 6:
                error = "당첨 번호 6개를 중복 없이 입력해주세요."
            elif any(n < 1 or n > 45 for n in winning):
                error = "번호는 1~45 사이여야 합니다."
            elif bonus < 1 or bonus > 45 or bonus in winning:
                error = "보너스 번호가 올바르지 않습니다."
            else:
                current_draw.winning_numbers = winning
                current_draw.bonus_number = bonus
                current_draw.is_drawn = True
                current_draw.draw_date = timezone.now()
                current_draw.save()

                for ticket in current_draw.tickets.all():
                    ticket.rank = ticket.calculate_rank()
                    ticket.save()

                LottoDraw.objects.create(round_number=current_draw.round_number + 1)
                message = f"제{current_draw.round_number}회 추첨 완료! 당첨 번호: {winning} + 보너스: {bonus}"
                current_draw = get_current_round()

    return render(request, "lotto/admin_draw.html", {
        "current_draw": current_draw,
        "message": message,
        "error": error,
    })


@user_passes_test(is_admin)
def admin_winners(request):
    draws = LottoDraw.objects.filter(is_drawn=True).prefetch_related("tickets")
    selected_round = request.GET.get("round")
    selected_draw = None
    winners = []

    if selected_round:
        selected_draw = get_object_or_404(LottoDraw, round_number=selected_round, is_drawn=True)
        winners = selected_draw.tickets.exclude(rank=0).order_by("rank")
    else:
        # 최근 추첨 회차 기본 선택
        selected_draw = LottoDraw.objects.filter(is_drawn=True).first()
        if selected_draw:
            winners = selected_draw.tickets.exclude(rank=0).order_by("rank")

    return render(request, "lotto/admin_winners.html", {
        "draws": draws,
        "selected_draw": selected_draw,
        "winners": winners,
    })
