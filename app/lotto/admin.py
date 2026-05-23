from django.contrib import admin
from .models import LottoDraw, LottoTicket


@admin.register(LottoDraw)
class LottoDrawAdmin(admin.ModelAdmin):
    list_display = ["round_number", "is_drawn", "winning_numbers", "bonus_number", "draw_date"]
    list_filter = ["is_drawn"]


@admin.register(LottoTicket)
class LottoTicketAdmin(admin.ModelAdmin):
    list_display = ["ticket_id", "draw", "numbers", "is_manual", "rank", "purchased_at"]
    list_filter = ["is_manual", "rank", "draw"]
