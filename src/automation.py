import pyautogui
import time
from window_manager import WindowManager
from screen_monitor import ScreenMonitor
from clipboard_manager import ClipboardManager
from config import CHAT_AREA_RATIO, SCREEN_CHECK_INTERVAL, KEY_DELAY, SCREEN_CHANGE_THRESHOLD, MAX_WAIT_TIMEOUT


class KakaoAutomation:
    """카카오톡 자동화 메인 클래스 - 클립보드 기반"""
    
    def __init__(self, target_text: str = "", wait_interval: int = 3, min_gold: int = 0):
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
