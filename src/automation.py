import pyautogui
import pyperclip
import time
from window_manager import WindowManager
from screen_monitor import ScreenMonitor
from clipboard_manager import ClipboardManager, UpgradeResult
from config import (
    CHAT_AREA_RATIO, SCREEN_CHECK_INTERVAL, KEY_DELAY, 
    SCREEN_CHANGE_THRESHOLD, MAX_WAIT_TIMEOUT,
    LEVEL_EXPECTED_COSTS, LEVEL_UPGRADE_COSTS
)
from strategy import BaseStrategy, StrategyType, create_strategy, StrategyDecision


class KakaoAutomation:
    """카카오톡 자동화 메인 클래스 - 클립보드 기반 (기존 호환)"""
    
    def __init__(self, target_text: str = "", wait_interval: int = 15, min_gold: int = 0):
        """
        Args:
            target_text: 찾을 텍스트 (선택사항)
            wait_interval: 응답 최대 대기 시간 (초) - 화면 변화 없을 시 타임아웃
            min_gold: 최소 골드 (이 값 이하면 중지, 0이면 비활성화)
        """
        self.target_text = target_text
        self.wait_interval = wait_interval
        self.min_gold = min_gold
        self.use_gold_check = min_gold > 0
        self.use_text_check = len(target_text) > 0
        self.is_running = False
        self.window_manager = WindowManager()
        self.screen_monitor = ScreenMonitor()
        self.clipboard_manager = ClipboardManager()
        
        # pyautogui 안전 설정
        pyautogui.FAILSAFE = True  # 마우스를 화면 모서리로 이동하면 중단
        pyautogui.PAUSE = KEY_DELAY  # 각 명령 사이 딜레이
        
    def send_command(self):
        """'/' Enter Enter 입력"""
        print("→ 명령 전송: / Enter Enter")
        
        # '/' 입력
        pyautogui.write('/')
        time.sleep(KEY_DELAY)
        
        # Enter 두 번
        pyautogui.press('enter')
        time.sleep(KEY_DELAY)
        pyautogui.press('enter')
        
    def run(self):
        """메인 자동화 루프"""
        print("=" * 60)
        print("자동 검키우기 시작 (클립보드 기반)")
        
        if self.use_text_check:
            print(f"타겟 텍스트: '{self.target_text}'")
        if self.use_gold_check:
            print(f"최소 골드: {self.min_gold:,}G")
        if not self.use_text_check and not self.use_gold_check:
            print("⚠️  중지 조건 없음 - 수동 중지만 가능")
            
        print(f"최대 대기 시간: {self.wait_interval}초")
        print("⚠️  GUI 중지 버튼으로 중지하세요")
        print("=" * 60)
        
        # 1. 카카오톡 윈도우 찾기
        print("\n[1단계] 카카오톡 대화창 찾기...")
        kakao_window = self.window_manager.find_kakao_window()
        
        if not kakao_window:
            raise Exception("카카오톡 대화창을 찾을 수 없습니다. 대화창을 열어주세요.")
        
        print(f"✓ 발견: {kakao_window['name']}")
        print(f"  위치: ({kakao_window['x']}, {kakao_window['y']})")
        print(f"  크기: {kakao_window['width']}x{kakao_window['height']}")
        
        # 2. 윈도우 포커스
        print("\n[2단계] 윈도우 포커스...")
        if not self.window_manager.focus_window(kakao_window['name']):
            print("⚠ 윈도우 포커스 실패, 계속 진행...")
        else:
            print("✓ 포커스 완료")
        
        time.sleep(0.5)
        
        # 3. 채팅 영역 설정
        print("\n[3단계] 채팅 영역 설정...")
        chat_x, chat_y, chat_width, chat_height = self.get_chat_area_bounds(kakao_window)
        print(f"✓ 채팅 영역: ({chat_x}, {chat_y}) {chat_width}x{chat_height}")
        
        # 클릭 위치 계산 (디버깅용 출력)
        from config import CHAT_CLICK_RATIO, INPUT_CLICK_RATIO
        
        chat_click_x = int(chat_x + chat_width * CHAT_CLICK_RATIO['x_ratio'])
        chat_click_y = int(chat_y + chat_height * CHAT_CLICK_RATIO['y_ratio'])
        print(f"✓ 채팅 클릭 위치: ({chat_click_x}, {chat_click_y})")
        
        input_click_x = int(kakao_window['x'] + kakao_window['width'] * INPUT_CLICK_RATIO['x_ratio'])
        input_click_y = int(kakao_window['y'] + kakao_window['height'] * INPUT_CLICK_RATIO['y_ratio'])
        print(f"✓ 입력 클릭 위치: ({input_click_x}, {input_click_y})")
        
        # 4. 클립보드 백업
        print("\n[4단계] 클립보드 백업...")
        self.clipboard_manager.backup_clipboard()
        print("✓ 클립보드 백업 완료")
        
        # 5. 자동화 루프 시작
        print("\n[5단계] 자동화 루프 시작")
        print("-" * 60)
        
        self.is_running = True
        iteration = 0
        last_clipboard_content = ""  # 이전 클립보드 내용 저장
        
        # 동적 y_ratio 관리
        default_chat_y_ratio = CHAT_CLICK_RATIO['y_ratio']  # 기본값 (0.42)
        current_chat_y_ratio = default_chat_y_ratio
        MIN_CHAT_Y_RATIO = 0.1  # 최소값
        
        try:
            while self.is_running:
                iteration += 1
                print(f"\n[반복 #{iteration}]")
                
                # 명령 전송
                self.send_command()
                
                # 클립보드 비우기 (새로운 복사 내용만 비교하기 위해)
                pyperclip.copy("")
                last_clipboard_content = ""  # 이전 클립보드 내용도 초기화
                print("→ 클립보드 초기화 완료")
                
                # 입력으로 인한 화면 변화 무시 (100ms 대기)
                print(f"→ 입력 안정화 대기 (100ms)...")
                time.sleep(0.1)
                
                # 초기 화면 캡처 (기준점 설정)
                print(f"→ 기준 화면 캡처 중...")
                self.screen_monitor.reset()
                self.screen_monitor.capture_area(chat_x, chat_y, chat_width, chat_height)
                print(f"  ✓ 기준점 설정 완료")
                
                # 화면 변화 감지 + 클립보드 확인 내부 루프
                should_retry_command = False
                
                while True:
                    if not self.is_running:
                        print("→ 중지 요청됨")
                        return
                    
                    # 화면 변화 감지 시작
                    print(f"→ 화면 변화 감지 시작 (최대 {self.wait_interval}초)...")
                    
                    start_time = time.time()
                    screen_changed = False
                    
                    # 화면 변화 감지 루프
                    while time.time() - start_time < self.wait_interval:
                        if not self.is_running:
                            print("→ 중지 요청됨")
                            return
                        
                        # 화면 변화 확인
                        if self.screen_monitor.has_screen_changed(
                            chat_x, chat_y, chat_width, chat_height, 
                            threshold=SCREEN_CHANGE_THRESHOLD
                        ):
                            print("✓ 화면 변화 감지! (상대방 응답)")
                            screen_changed = True
                            break
                        
                        time.sleep(SCREEN_CHECK_INTERVAL)
                    
                    # 화면 변화가 없으면 명령 재전송
                    if not screen_changed:
                        print(f"→ {self.wait_interval}초 동안 화면 변화 없음, 명령 재전송...")
                        should_retry_command = True
                        break
                    
                    # 메시지 완전 렌더링 대기 (200ms)
                    print(f"→ 메시지 렌더링 대기 (200ms)...")
                    time.sleep(0.2)
                    
                    print(f"→ 클립보드로 대화 내용 확인 중... (y_ratio: {current_chat_y_ratio:.2f})")
                    
                    # 대화 내용 복사 (동적 y_ratio 전달)
                    content = self.clipboard_manager.copy_chat_content(
                        chat_x, chat_y, chat_width, chat_height,
                        kakao_window,
                        chat_y_ratio=current_chat_y_ratio
                    )
                    
                    # 클립보드 내용이 이전과 동일하면 y_ratio 조정 후 화면 변화 감지 재실행
                    if content == last_clipboard_content:
                        if current_chat_y_ratio > MIN_CHAT_Y_RATIO:
                            current_chat_y_ratio -= 0.01
                            print(f"→ 클립보드 내용 동일, y_ratio: {current_chat_y_ratio:.2f}로 재시도...")
                        else:
                            current_chat_y_ratio = default_chat_y_ratio
                            print(f"→ 최소값 도달, y_ratio: {current_chat_y_ratio:.2f}로 리셋...")
                        # 기준 화면 다시 캡처
                        self.screen_monitor.reset()
                        self.screen_monitor.capture_area(chat_x, chat_y, chat_width, chat_height)
                        continue
                    
                    # 클립보드 내용 갱신 및 y_ratio 리셋
                    last_clipboard_content = content
                    current_chat_y_ratio = default_chat_y_ratio  # 기본값으로 리셋
                    
                    # 클립보드 내용 전체 출력
                    print("\n" + "="*60)
                    print("[클립보드 내용 시작]")
                    print("-"*60)
                    print(content)
                    print("-"*60)
                    print("[클립보드 내용 종료]")
                    print("="*60 + "\n")
                    
                    should_stop = False
                    stop_reason = ""
                    
                    # 1. 타겟 텍스트 확인
                    if self.use_text_check and self.target_text in content:
                        should_stop = True
                        stop_reason = f"타겟 텍스트 '{self.target_text}' 발견"
                    
                    # 2. 골드 확인
                    if self.use_gold_check:
                        is_below_threshold, current_gold = self.clipboard_manager.check_gold_threshold(
                            content, self.min_gold
                        )
                        
                        if current_gold != -1:
                            print(f"  💰 현재 골드: {current_gold:,}G (최소: {self.min_gold:,}G)")
                            
                            if is_below_threshold:
                                should_stop = True
                                stop_reason = f"골드 부족 (현재: {current_gold:,}G ≤ 최소: {self.min_gold:,}G)"
                    
                    # 중지 조건 확인
                    if should_stop:
                        print(f"\n{'='*60}")
                        print(f"✓✓✓ {stop_reason}")
                        print(f"✓✓✓ 총 {iteration}번 반복 후 완료")
                        print(f"{'='*60}")
                        self.is_running = False
                        return
                    else:
                        if self.use_text_check:
                            print(f"  → 타겟 텍스트 없음")
                        if self.use_gold_check and current_gold == -1:
                            print(f"  → 골드 정보 없음")
                        print(f"  → 재시도...")
                        break  # 내부 루프 탈출 → 명령 재전송
                
                # 명령 재전송이 필요하면 continue
                if should_retry_command:
                    continue
                    
        finally:
            # 클립보드 복원
            print("\n[정리] 클립보드 복원 중...")
            self.clipboard_manager.restore_clipboard()
            
    def stop(self):
        """중지"""
        print("\n[중지 요청]")
        self.is_running = False
        
    def get_chat_area_bounds(self, window: dict) -> tuple:
        """
        채팅 메시지 영역 좌표 계산
        
        Args:
            window: 윈도우 정보
            
        Returns:
            tuple: (x, y, width, height)
        """
        # 윈도우 크기 기준으로 채팅 영역 계산
        win_x = window['x']
        win_y = window['y']
        win_width = window['width']
        win_height = window['height']
        
        # config에서 설정된 비율로 영역 계산
        chat_x = int(win_x + win_width * CHAT_AREA_RATIO['x_offset'])
        chat_y = int(win_y + win_height * CHAT_AREA_RATIO['y_offset'])
        chat_width = int(win_width * CHAT_AREA_RATIO['width_ratio'])
        chat_height = int(win_height * CHAT_AREA_RATIO['height_ratio'])
        
        return (chat_x, chat_y, chat_width, chat_height)


class StrategyAutomation:
    """전략 기반 강화/판매 자동화 클래스"""
    
    def __init__(
        self,
        strategy: BaseStrategy,
        target_level: int = 18,
        min_sell_level: int = 12,
        min_gold: int = 0,
        wait_interval: int = 15
    ):
        """
        Args:
            strategy: 사용할 전략 객체
            target_level: 목표 레벨
            min_sell_level: 판매 가능 최소 레벨
            min_gold: 최소 골드 (이 값 이하면 중지)
            wait_interval: 응답 대기 시간 (초)
        """
        self.strategy = strategy
        self.target_level = target_level
        self.min_sell_level = min_sell_level
        self.min_gold = min_gold
        self.wait_interval = wait_interval
        
        self.is_running = False
        self.window_manager = WindowManager()
        self.screen_monitor = ScreenMonitor()
        self.clipboard_manager = ClipboardManager()
        
        # 상태 추적
        self.current_level = 0
        self.total_spent = 0  # 현재 검에 소모한 총 골드
        self.total_earned = 0  # 판매로 얻은 총 골드
        self.swords_sold = 0  # 판매한 검 수
        self.upgrade_count = 0  # 강화 시도 횟수
        self.success_count = 0
        self.maintain_count = 0
        self.destroy_count = 0
        
        # pyautogui 안전 설정
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = KEY_DELAY
    
    def send_game_command(self, command: str):
        """
        게임 커맨드 전송
        
        Args:
            command: '강화' 또는 '판매'
        """
        print(f"→ 명령 전송: /{command}")
        
        # '/' 입력
        pyautogui.write('/')
        time.sleep(KEY_DELAY)
        
        # 한글 입력을 위해 pyperclip 사용
        # 클립보드 복사 후 충분한 딜레이 필요
        pyperclip.copy(command)
        time.sleep(0.1)  # 클립보드 준비 대기
        
        # command+v를 분리해서 더 안정적으로 입력
        pyautogui.keyDown('command')
        time.sleep(0.05)
        pyautogui.press('v')
        time.sleep(0.05)
        pyautogui.keyUp('command')
        time.sleep(KEY_DELAY)
        
        # Enter 두 번
        pyautogui.press('enter')
        time.sleep(KEY_DELAY)
        pyautogui.press('enter')
    
    def log_status(self, decision: StrategyDecision = None):
        """현재 상태 로깅"""
        expected = LEVEL_EXPECTED_COSTS.get(self.current_level, 0)
        progress = (self.total_spent / expected * 100) if expected > 0 else 0
        
        print(f"\n{'─'*60}")
        print(f"📊 현재 상태")
        print(f"  ⚔️  현재 레벨: +{self.current_level} (목표: +{self.target_level})")
        print(f"  💸 누적 소모: {self.total_spent:,}G (기대: {expected:,}G)")
        print(f"  📈 진행률: {progress:.1f}%")
        print(f"  🎯 강화: {self.upgrade_count}회 (성공: {self.success_count}, 유지: {self.maintain_count}, 파괴: {self.destroy_count})")
        print(f"  💰 판매 수익: {self.total_earned:,}G ({self.swords_sold}개 판매)")
        
        if decision:
            action = "판매" if decision.should_sell else "계속 강화"
            print(f"\n⚖️  전략 판단: {action}")
            print(f"  📝 이유: {decision.reason}")
            if decision.should_sell:
                print(f"  💵 예상 순이익: {decision.profit:,}G")
        print(f"{'─'*60}\n")
    
    def reset_sword_state(self):
        """검 상태 초기화 (파괴 또는 판매 후)"""
        self.current_level = 0
        self.total_spent = 0
    
    def run(self):
        """메인 자동화 루프"""
        print("=" * 60)
        print("🎮 전략 기반 검 강화 자동화 시작")
        print(f"  📌 전략: {type(self.strategy).__name__}")
        print(f"  🎯 목표 레벨: +{self.target_level}")
        print(f"  📉 판매 가능 레벨: +{self.min_sell_level}")
        if self.min_gold > 0:
            print(f"  💰 최소 골드: {self.min_gold:,}G")
        print(f"  ⏱️  응답 대기: {self.wait_interval}초")
        print("=" * 60)
        
        # 1. 카카오톡 윈도우 찾기
        print("\n[1단계] 카카오톡 대화창 찾기...")
        kakao_window = self.window_manager.find_kakao_window()
        
        if not kakao_window:
            raise Exception("카카오톡 대화창을 찾을 수 없습니다.")
        
        print(f"✓ 발견: {kakao_window['name']}")
        
        # 2. 윈도우 포커스
        print("\n[2단계] 윈도우 포커스...")
        self.window_manager.focus_window(kakao_window['name'])
        time.sleep(0.5)
        
        # 3. 채팅 영역 설정
        print("\n[3단계] 채팅 영역 설정...")
        chat_x, chat_y, chat_width, chat_height = self._get_chat_area_bounds(kakao_window)
        
        from config import CHAT_CLICK_RATIO
        default_chat_y_ratio = CHAT_CLICK_RATIO['y_ratio']
        current_chat_y_ratio = default_chat_y_ratio
        MIN_CHAT_Y_RATIO = 0.1
        
        # 4. 클립보드 백업
        print("\n[4단계] 클립보드 백업...")
        self.clipboard_manager.backup_clipboard()
        
        # 5. 자동화 루프
        print("\n[5단계] 자동화 시작")
        print("-" * 60)
        
        self.is_running = True
        iteration = 0
        last_clipboard_content = ""
        
        try:
            while self.is_running:
                iteration += 1
                
                # 현재 상태 출력
                print(f"\n{'='*60}")
                print(f"[반복 #{iteration}] 강화 실행")
                
                # 강화 명령 전송
                self.send_game_command("강화")
                
                # 클립보드 초기화
                pyperclip.copy("")
                last_clipboard_content = ""
                
                time.sleep(0.1)
                
                # 화면 캡처
                self.screen_monitor.reset()
                self.screen_monitor.capture_area(chat_x, chat_y, chat_width, chat_height)
                
                # 응답 대기 및 처리
                content = self._wait_for_response(
                    chat_x, chat_y, chat_width, chat_height,
                    kakao_window, last_clipboard_content,
                    current_chat_y_ratio, default_chat_y_ratio, MIN_CHAT_Y_RATIO
                )
                
                if content is None:
                    continue  # 재시도
                
                last_clipboard_content = content
                current_chat_y_ratio = default_chat_y_ratio
                
                # 게임 응답 파싱
                response = self.clipboard_manager.parse_game_response(content)
                
                if response is None:
                    print("⚠️  게임 응답 파싱 실패, 재시도...")
                    continue
                
                # 강화 결과 처리
                self.upgrade_count += 1
                self.total_spent += response.used_gold
                
                if response.result == UpgradeResult.SUCCESS:
                    self.success_count += 1
                    prev = response.previous_level if response.previous_level else "?"
                    print(f"✨ 강화 성공! +{prev} → +{response.current_level}")
                    self.current_level = response.current_level
                    
                elif response.result == UpgradeResult.MAINTAIN:
                    self.maintain_count += 1
                    print(f"💦 강화 유지: +{response.current_level}")
                    self.current_level = response.current_level
                    
                elif response.result == UpgradeResult.DESTROY:
                    self.destroy_count += 1
                    print(f"💥 강화 파괴!")
                    self.reset_sword_state()
                    continue  # 다시 +0부터 시작
                
                elif response.result == UpgradeResult.SELL:
                    # 외부에서 판매됨 (수동 또는 이전 세션 응답)
                    earned = -response.used_gold if response.used_gold < 0 else 0
                    self.total_earned += earned
                    self.swords_sold += 1
                    print(f"💶 판매 감지! (외부 판매)")
                    print(f"  💵 획득 골드: {earned:,}G")
                    print(f"  💰 현재 보유: {response.remaining_gold:,}G")
                    self.reset_sword_state()
                    continue  # 새 검 +0부터 시작
                
                print(f"  💸 사용: {response.used_gold:,}G | 💰 남은: {response.remaining_gold:,}G")
                
                # 골드 체크 (파산 방지)
                if self.min_gold > 0 and response.remaining_gold <= self.min_gold:
                    print(f"\n{'='*60}")
                    print(f"⚠️  골드 부족! 현재: {response.remaining_gold:,}G ≤ 최소: {self.min_gold:,}G")
                    print(f"{'='*60}")
                    self.is_running = False
                    return
                
                # 목표 도달 확인
                if self.current_level >= self.target_level:
                    print(f"\n{'='*60}")
                    print(f"🎉🎉🎉 목표 달성! +{self.current_level} 도달!")
                    self.log_status()
                    print(f"{'='*60}")
                    self.is_running = False
                    return
                
                # 전략 판단
                decision = self.strategy.should_sell(
                    current_level=self.current_level,
                    spent_gold=self.total_spent,
                    remaining_gold=response.remaining_gold,
                    target_level=self.target_level,
                    min_sell_level=self.min_sell_level
                )
                
                self.log_status(decision)
                
                # 적응형 전략: 파산 위험으로 강화 불가 시 중지
                if "파산 위험" in decision.reason and not decision.should_sell:
                    print(f"\n{'='*60}")
                    print(f"⛔ 파산 위험! 골드 부족으로 강화를 계속할 수 없습니다.")
                    print(f"  💰 남은 골드: {response.remaining_gold:,}G")
                    print(f"  💡 골드를 충전하거나 다른 전략을 시도하세요.")
                    self.log_status()
                    print(f"{'='*60}")
                    self.is_running = False
                    return
                
                # 적응형 전략: 동적 목표 도달 확인
                if "목표 레벨" in decision.reason and "도달" in decision.reason:
                    print(f"\n{'='*60}")
                    print(f"🎉🎉🎉 {decision.reason}")
                    self.log_status()
                    print(f"{'='*60}")
                    self.is_running = False
                    return
                
                # 판매 결정
                if decision.should_sell:
                    print(f"💰 판매 실행!")
                    self.send_game_command("판매")
                    
                    # 클립보드 초기화
                    pyperclip.copy("")
                    
                    time.sleep(0.1)
                    
                    # 화면 캡처 (판매 응답 감지용)
                    self.screen_monitor.reset()
                    self.screen_monitor.capture_area(chat_x, chat_y, chat_width, chat_height)
                    
                    # 판매 후에는 클릭 y_ratio를 0.1 증가 (최대 0.99)
                    sell_chat_y_ratio = min(current_chat_y_ratio + 0.1, 0.99)
                    print(f"  → 판매 응답 클릭 y_ratio: {sell_chat_y_ratio:.2f}")
                    
                    # 판매 응답 대기 (화면 변화 감지)
                    sell_content = self._wait_for_response(
                        chat_x, chat_y, chat_width, chat_height,
                        kakao_window, last_clipboard_content,
                        sell_chat_y_ratio, default_chat_y_ratio + 0.1, MIN_CHAT_Y_RATIO
                    )
                    
                    if sell_content:
                        last_clipboard_content = sell_content
                        print(f"\n[판매 응답]")
                        # 판매 응답에서 획득 골드 파싱
                        import re
                        gold_match = re.search(r'💶획득\s*골드[:：]\s*\+?([\d,]+)\s*G', sell_content)
                        if gold_match:
                            actual_sell_price = int(gold_match.group(1).replace(',', ''))
                            print(f"  💶 획득 골드: {actual_sell_price:,}G")
                            self.total_earned += actual_sell_price
                        else:
                            # 파싱 실패 시 기대값 사용
                            sell_price = LEVEL_EXPECTED_COSTS.get(self.current_level, 0)
                            self.total_earned += sell_price
                            print(f"  💵 예상 수익: {sell_price:,}G")
                    else:
                        # 응답 없으면 기대값 사용
                        sell_price = LEVEL_EXPECTED_COSTS.get(self.current_level, 0)
                        self.total_earned += sell_price
                        print(f"  💵 예상 수익: {sell_price:,}G")
                    
                    self.swords_sold += 1
                    
                    print(f"  ✓ +{self.current_level} 검 판매 완료!")
                    print(f"  📊 순이익: {self.total_earned - self.total_spent:,}G (누적)")
                    
                    # 상태 초기화
                    self.reset_sword_state()
                    
        finally:
            print("\n[정리] 클립보드 복원 중...")
            self.clipboard_manager.restore_clipboard()
            
            # 최종 통계
            print(f"\n{'='*60}")
            print(f"📊 최종 통계")
            print(f"  🎯 강화 시도: {self.upgrade_count}회")
            print(f"  ✨ 성공: {self.success_count}회")
            print(f"  💦 유지: {self.maintain_count}회")
            print(f"  💥 파괴: {self.destroy_count}회")
            print(f"  💰 총 판매 수익: {self.total_earned:,}G ({self.swords_sold}개)")
            print(f"{'='*60}")
    
    def _wait_for_response(
        self, chat_x, chat_y, chat_width, chat_height,
        kakao_window, last_content, 
        current_y_ratio, default_y_ratio, min_y_ratio
    ):
        """응답 대기 및 클립보드 내용 반환"""
        
        while True:
            if not self.is_running:
                return None
            
            print(f"→ 화면 변화 감지 중 (최대 {self.wait_interval}초)...")
            
            start_time = time.time()
            screen_changed = False
            
            while time.time() - start_time < self.wait_interval:
                if not self.is_running:
                    return None
                
                if self.screen_monitor.has_screen_changed(
                    chat_x, chat_y, chat_width, chat_height,
                    threshold=SCREEN_CHANGE_THRESHOLD
                ):
                    print("✓ 화면 변화 감지!")
                    screen_changed = True
                    break
                
                time.sleep(SCREEN_CHECK_INTERVAL)
            
            if not screen_changed:
                print(f"→ 응답 없음, 재시도...")
                return None
            
            time.sleep(0.2)
            
            content = self.clipboard_manager.copy_chat_content(
                chat_x, chat_y, chat_width, chat_height,
                kakao_window,
                chat_y_ratio=current_y_ratio
            )
            
            if content == last_content:
                if current_y_ratio > min_y_ratio:
                    current_y_ratio -= 0.01
                    print(f"→ 내용 동일, y_ratio 조정: {current_y_ratio:.2f}")
                else:
                    current_y_ratio = default_y_ratio
                self.screen_monitor.reset()
                self.screen_monitor.capture_area(chat_x, chat_y, chat_width, chat_height)
                continue
            
            return content
    
    def _get_chat_area_bounds(self, window: dict) -> tuple:
        """채팅 영역 좌표 계산"""
        win_x = window['x']
        win_y = window['y']
        win_width = window['width']
        win_height = window['height']
        
        chat_x = int(win_x + win_width * CHAT_AREA_RATIO['x_offset'])
        chat_y = int(win_y + win_height * CHAT_AREA_RATIO['y_offset'])
        chat_width = int(win_width * CHAT_AREA_RATIO['width_ratio'])
        chat_height = int(win_height * CHAT_AREA_RATIO['height_ratio'])
        
        return (chat_x, chat_y, chat_width, chat_height)
    
    def stop(self):
        """중지"""
        print("\n[중지 요청]")
        self.is_running = False
