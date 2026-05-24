from django.db import models
from django.contrib.auth.models import User

class LottoRound(models.Model):
    """추첨 회차 정보 (관리자가 제어)"""
    round_number = models.PositiveIntegerField(unique=True, verbose_name="회차")
    draw_date = models.DateTimeField(auto_now_add=True, verbose_name="추첨일")
    is_drawn = models.BooleanField(default=False, verbose_name="추첨 완료 여부")
    
    # 당첨 번호 6개와 보너스 번호
    num1 = models.PositiveSmallIntegerField(null=True, blank=True)
    num2 = models.PositiveSmallIntegerField(null=True, blank=True)
    num3 = models.PositiveSmallIntegerField(null=True, blank=True)
    num4 = models.PositiveSmallIntegerField(null=True, blank=True)
    num5 = models.PositiveSmallIntegerField(null=True, blank=True)
    num6 = models.PositiveSmallIntegerField(null=True, blank=True)
    bonus_num = models.PositiveSmallIntegerField(null=True, blank=True)

    def __str__(self):
        return f"제 {self.round_number}회 추첨"

class LottoTicket(models.Model):
    """사용자가 구매한 복권 티켓"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="구매자")
    lotto_round = models.ForeignKey(LottoRound, on_delete=models.CASCADE, verbose_name="회차")
    purchase_date = models.DateTimeField(auto_now_add=True, verbose_name="구매 일시")
    is_auto = models.BooleanField(default=True, verbose_name="자동 여부(False면 수동)")
    
    # 사용자가 선택한 번호 6개
    n1 = models.PositiveSmallIntegerField()
    n2 = models.PositiveSmallIntegerField()
    n3 = models.PositiveSmallIntegerField()
    n4 = models.PositiveSmallIntegerField()
    n5 = models.PositiveSmallIntegerField()
    n6 = models.PositiveSmallIntegerField()
    
    # 당첨 등수 (1~5등, 낙첨은 0, 추첨 전엔 Null)
    rank = models.IntegerField(null=True, blank=True, verbose_name="당첨 등수")

    def __str__(self):
        return f"{self.user.username}의 {self.lotto_round.round_number}회차 티켓"