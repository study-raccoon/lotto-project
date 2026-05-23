import uuid
from django.db import models


class LottoDraw(models.Model):
    """로또 회차 (추첨 정보)"""
    round_number = models.PositiveIntegerField(unique=True, verbose_name="회차")
    winning_numbers = models.JSONField(default=list, verbose_name="당첨 번호")
    bonus_number = models.PositiveIntegerField(null=True, blank=True, verbose_name="보너스 번호")
    is_drawn = models.BooleanField(default=False, verbose_name="추첨 완료")
    draw_date = models.DateTimeField(null=True, blank=True, verbose_name="추첨 일시")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-round_number"]
        verbose_name = "로또 회차"
        verbose_name_plural = "로또 회차 목록"

    def __str__(self):
        return f"제{self.round_number}회"


class LottoTicket(models.Model):
    """로또 티켓"""
    RANK_CHOICES = [
        (1, "1등"),
        (2, "2등"),
        (3, "3등"),
        (4, "4등"),
        (5, "5등"),
        (0, "낙첨"),
    ]

    ticket_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True, verbose_name="티켓 번호")
    numbers = models.JSONField(verbose_name="선택 번호")
    is_manual = models.BooleanField(default=True, verbose_name="수동 여부")
    draw = models.ForeignKey(
        LottoDraw,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tickets",
        verbose_name="회차",
    )
    rank = models.IntegerField(null=True, blank=True, choices=RANK_CHOICES, verbose_name="당첨 등수")
    purchased_at = models.DateTimeField(auto_now_add=True, verbose_name="구매 일시")

    class Meta:
        ordering = ["-purchased_at"]
        verbose_name = "로또 티켓"
        verbose_name_plural = "로또 티켓 목록"

    def __str__(self):
        return f"티켓 {str(self.ticket_id)[:8]}... - {self.draw}"

    def calculate_rank(self):
        """당첨 등수 계산"""
        if not self.draw or not self.draw.is_drawn:
            return None

        winning = set(self.draw.winning_numbers)
        bonus = self.draw.bonus_number
        my_numbers = set(self.numbers)

        match_count = len(winning & my_numbers)
        has_bonus = bonus in my_numbers

        if match_count == 6:
            return 1
        elif match_count == 5 and has_bonus:
            return 2
        elif match_count == 5:
            return 3
        elif match_count == 4:
            return 4
        elif match_count == 3:
            return 5
        else:
            return 0
