from django.contrib import admin
from .models import LottoRound, LottoTicket

@admin.register(LottoRound)
class LottoRoundAdmin(admin.ModelAdmin):
    list_display = ('round_number', 'draw_date', 'is_drawn', 'winning_numbers_display')
    
    def winning_numbers_display(self, obj):
        if obj.is_drawn:
            return f"[{obj.num1}, {obj.num2}, {obj.num3}, {obj.num4}, {obj.num5}, {obj.num6}] + 보너스 {obj.bonus_num}"
        return "추첨 대기 중"
    winning_numbers_display.short_description = "당첨 번호"

@admin.register(LottoTicket)
class LottoTicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'lotto_round', 'selection_display', 'numbers_display', 'rank')
    list_filter = ('lotto_round', 'rank')

    def selection_display(self, obj):
        return "자동" if obj.is_auto else "수동"
    selection_display.short_description = "자동/수동"

    def numbers_display(self, obj):
        return f"[{obj.n1}, {obj.n2}, {obj.n3}, {obj.n4}, {obj.n5}, {obj.n6}]"
    numbers_display.short_description = "선택 번호"