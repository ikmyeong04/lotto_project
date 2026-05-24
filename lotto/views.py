import random
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import LottoRound, LottoTicket

def index(request):
    """메인 페이지: 현재 진행 중인 회차 정보와 최근 당첨 번호 보여주기"""
    # 아직 추첨되지 않은 가장 최신 회차 가져오기
    current_round = LottoRound.objects.filter(is_drawn=False).order_by('round_number').first()
    
    # 최근에 추첨 완료된 회차들 가져오기
    past_rounds = LottoRound.objects.filter(is_drawn=True).order_by('-round_number')
    
    context = {
        'current_round': current_round,
        'past_rounds': past_rounds,
    }
    return render(request, 'lotto/index.html', context)

@login_required
def buy_ticket(request):
    """로또 구매 로직 (POST 요청 처리)"""
    if request.method == 'POST':
        round_id = request.POST.get('round_id')
        lotto_round = get_object_or_404(LottoRound, id=round_id)
        
        # 관리자가 이미 추첨을 끝낸 회차라면 구매 불가
        if lotto_round.is_drawn:
            messages.error(request, "이미 추첨이 완료된 회차입니다.")
            return redirect('lotto:index')
            
        mode = request.POST.get('mode') # 'AUTO' 또는 'MANUAL'
        
        if mode == 'AUTO':
            # 1~45 중 중복 없이 6개 번호 무작위 추출 후 정렬
            numbers = sorted(random.sample(range(1, 46), 6))
            is_auto = True
        else:
            # 사용자가 화면에서 고른 수동 번호 6개 가져오기
            try:
                selected_nums = request.POST.getlist('manual_numbers')
                # 숫자로 변환하고 정렬
                numbers = sorted([int(n) for n in selected_nums])
                if len(set(numbers)) != 6 or any(n < 1 or n > 45 for n in numbers):
                    raise ValueError
                is_auto = False
            except (ValueError, TypeError):
                messages.error(request, "1부터 45 사이의 서로 다른 숫자 6개를 올바르게 골라주세요.")
                return redirect('lotto:index')

        # 티켓 저장하기
        LottoTicket.objects.create(
            user=request.user,
            lotto_round=lotto_round,
            is_auto=is_auto,
            n1=numbers[0], n2=numbers[1], n3=numbers[2],
            n4=numbers[3], n5=numbers[4], n6=numbers[5]
        )
        messages.success(request, f"로또 번호 {numbers} 구매가 완료되었습니다!")
        return redirect('lotto:my_tickets')
        
    return redirect('lotto:index')

@login_required
def my_tickets(request):
    """사용자가 자기가 산 로또 내역과 당첨 결과를 확인하는 마이페이지"""
    tickets = LottoTicket.objects.filter(user=request.user).order_by('-purchase_date')
    return render(request, 'lotto/my_tickets.html', {'tickets': tickets})

@login_required
def run_draw(request, round_id):
    """관리자가 버튼을 누르면 해당 회차의 당첨 번호를 뽑고 구매한 티켓들의 등수를 매기는 기능"""
    # 안전장치: 최고 관리자(Superuser)만 이 주소에 접근할 수 있게 제한
    if not request.user.is_superuser:
        messages.error(request, "관리자만 추첨을 진행할 수 있습니다.")
        return redirect('lotto:index')
        
    lotto_round = get_object_or_404(LottoRound, id=round_id)
    
    if lotto_round.is_drawn:
        messages.error(request, "이미 추첨이 완료된 회차입니다.")
        return redirect('lotto:index')
        
    # 1. 1~45 중 중복 없이 당첨 번호 6개 + 보너스 번호 1개 무작위 추출
    all_nums = random.sample(range(1, 46), 7)
    winning_nums = sorted(all_nums[:6]) # 앞의 6개는 당첨 번호 (정렬)
    bonus_num = all_nums[6]             # 마지막 1개는 보너스 번호
    
    # 2. 회차 테이블에 당첨 번호 저장 및 추첨 완료 표시
    lotto_round.num1 = winning_nums[0]
    lotto_round.num2 = winning_nums[1]
    lotto_round.num3 = winning_nums[2]
    lotto_round.num4 = winning_nums[3]
    lotto_round.num5 = winning_nums[4]
    lotto_round.num6 = winning_nums[5]
    lotto_round.bonus_num = bonus_num
    lotto_round.is_drawn = True
    lotto_round.save()
    
    # 3. 이 회차에 판매된 모든 티켓을 가져와서 등수 계산하기
    tickets = LottoTicket.objects.filter(lotto_round=lotto_round)
    winning_set = set(winning_nums)
    
    for ticket in tickets:
        user_nums = {ticket.n1, ticket.n2, ticket.n3, ticket.n4, ticket.n5, ticket.n6}
        # 몇 개 맞췄는지 교집합 개수 계산
        match_count = len(user_nums.intersection(winning_set))
        
        # 실제 로또 규칙 적용
        if match_count == 6:
            rank = 1
        elif match_count == 5 and (bonus_num in user_nums):
            rank = 2
        elif match_count == 5:
            rank = 3
        elif match_count == 4:
            rank = 4
        elif match_count == 3:
            rank = 5
        else:
            rank = 0 # 낙첨
            
        ticket.rank = rank
        ticket.save()
        
    messages.success(request, f"제 {lotto_round.round_number}회차 추첨이 완료되었습니다! 당첨번호: {winning_nums} + [{bonus_num}]")
    return redirect('lotto:index')