import pyautogui
import pyperclip
import time
import re


class ClipboardManager:
    """클립보드 관리 클래스"""
    
    def __init__(self):
        """초기화"""
        self.original_clipboard = None
        
    def backup_clipboard(self):
        """현재 클립보드 내용 백업"""
        try:
            self.original_clipboard = pyperclip.paste()
        except Exception as e:
            print(f"⚠️  클립보드 백업 실패: {e}")
            self.original_clipboard = None
    
    def restore_clipboard(self):
        """원래 클립보드 내용 복원"""
        if self.original_clipboard is not None:
            try:
                pyperclip.copy(self.original_clipboard)
                print("✓ 클립보드 복원 완료")
            except Exception as e:
                print(f"⚠️  클립보드 복원 실패: {e}")
    
    def copy_chat_content(self, chat_x: int, chat_y: int, chat_width: int, chat_height: int,
                          window_info: dict, chat_y_ratio: float = None) -> str:
        """
        대화 내용을 클립보드로 복사
        
        Args:
            chat_x, chat_y: 채팅 영역 좌표
            chat_width, chat_height: 채팅 영역 크기
            window_info: 윈도우 전체 정보 (입력창 위치 계산용)
            chat_y_ratio: 채팅 영역 클릭 y 비율 (None이면 config 기본값 사용)
            
        Returns:
            str: 복사된 텍스트 내용
        """
        try:
            from config import CHAT_CLICK_RATIO, INPUT_CLICK_RATIO
            
            # 1. 채팅 영역 클릭 (포커스 이동) - 동적 y_ratio 지원
            y_ratio = chat_y_ratio if chat_y_ratio is not None else CHAT_CLICK_RATIO['y_ratio']
            chat_click_x = int(chat_x + chat_width * CHAT_CLICK_RATIO['x_ratio'])
            chat_click_y = int(chat_y + chat_height * y_ratio)
            
            print(f"  → 채팅 영역 클릭: ({chat_click_x}, {chat_click_y})")
            pyautogui.click(chat_click_x, chat_click_y)
            time.sleep(0.15)
            
            # 2. 전체 선택 (Cmd+A)
            pyautogui.hotkey('command', 'a')
            time.sleep(0.15)
            
            # 3. 복사 (Cmd+C)
            pyautogui.hotkey('command', 'c')
            time.sleep(0.2)
            
            # 4. 클립보드 내용 가져오기
            content = pyperclip.paste()
            
            # 5. 입력창 클릭 (포커스 복귀) - config에서 설정 가능
            input_click_x = int(window_info['x'] + window_info['width'] * INPUT_CLICK_RATIO['x_ratio'])
            input_click_y = int(window_info['y'] + window_info['height'] * INPUT_CLICK_RATIO['y_ratio'])
            
            print(f"  → 입력창 클릭: ({input_click_x}, {input_click_y})")
            pyautogui.click(input_click_x, input_click_y)
            time.sleep(0.15)
            
            return content
            
        except Exception as e:
            print(f"⚠️  클립보드 복사 오류: {e}")
            return ""
    
    def check_target_text(self, target_text: str, chat_x: int, chat_y: int, 
                          chat_width: int, chat_height: int, window_info: dict) -> tuple[bool, str]:
        """
        대화 내용을 복사하고 타겟 텍스트 확인
        
        Args:
            target_text: 찾을 텍스트
            chat_x, chat_y: 채팅 영역 좌표
            chat_width, chat_height: 채팅 영역 크기
            window_info: 윈도우 전체 정보
            
        Returns:
            tuple: (타겟 발견 여부, 복사된 내용)
        """
        content = self.copy_chat_content(chat_x, chat_y, chat_width, chat_height, window_info)
        
        if content:
            # 디버깅용 출력 (최대 100자)
            preview = content[:100].replace('\n', ' ')
            print(f"[클립보드] {preview}...")
            
            # 타겟 텍스트 확인
            found = target_text in content
            return (found, content)
        
        return (False, "")
    
    def extract_remaining_gold(self, content: str) -> int:
        """
        대화 내용에서 "남은 골드" 추출
        
        Args:
            content: 전체 대화 내용
            
        Returns:
            int: 남은 골드 (추출 실패 시 -1)
        """
        try:
            # 패턴: "💰남은 골드: 104,001,779G" 또는 "남은 골드: 1,234G"
            pattern = r'💰?남은\s*골드[:：]\s*([\d,]+)\s*G'
            matches = re.findall(pattern, content)
            
            if matches:
                # 가장 마지막 골드 값 사용
                last_gold_str = matches[-1]
                # 콤마 제거하고 정수로 변환
                gold = int(last_gold_str.replace(',', ''))
                return gold
            
            return -1  # 골드 정보 없음
            
        except Exception as e:
            print(f"⚠️  골드 추출 오류: {e}")
            return -1
    
    def check_gold_threshold(self, content: str, min_gold: int) -> tuple[bool, int]:
        """
        남은 골드가 최소값 이하인지 확인
        
        Args:
            content: 대화 내용
            min_gold: 최소 골드 (이 값 이하면 중지)
            
        Returns:
            tuple: (중지 여부, 추출된 골드)
        """
        current_gold = self.extract_remaining_gold(content)
        
        if current_gold == -1:
            # 골드 정보 없음
            return (False, -1)
        
        # 최소 골드 이하면 중지
        should_stop = current_gold <= min_gold
        return (should_stop, current_gold)
    
    def get_last_message(self, content: str) -> str:
        """
        대화 내용에서 마지막 메시지 추출
        
        Args:
            content: 전체 대화 내용
            
        Returns:
            str: 마지막 메시지 (간략)
        """
        lines = content.strip().split('\n')
        if lines:
            # 마지막 비어있지 않은 줄 반환
            for line in reversed(lines):
                if line.strip():
                    return line.strip()
        return ""

