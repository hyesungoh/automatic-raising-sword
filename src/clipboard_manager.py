import pyautogui
import pyperclip
import time
import re
from dataclasses import dataclass
from typing import Optional
from enum import Enum


class UpgradeResult(Enum):
    """강화 결과 타입"""
    SUCCESS = "success"
    MAINTAIN = "maintain"
    DESTROY = "destroy"
    SELL = "sell"  # 판매 (수동 또는 외부)
    UNKNOWN = "unknown"


@dataclass
class GameResponse:
    """게임 응답 파싱 결과"""
    result: UpgradeResult
    current_level: int
    previous_level: Optional[int]  # 성공 시 이전 레벨
    used_gold: int
    remaining_gold: int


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
    
    def get_last_response(self, content: str) -> str:
        """
        여러 응답 중 마지막 게임 응답 블록만 추출
        
        Args:
            content: 전체 대화 내용 (여러 응답 포함 가능)
            
        Returns:
            str: 마지막 게임 응답 블록
        """
        # 게임 응답 시작 패턴들 (강화 + 판매)
        response_patterns = [
            r'〖✨강화 성공✨',
            r'〖💦강화 유지💦〗',
            r'〖💥강화 파괴💥〗',
            r'〖검 판매〗',  # 판매 응답 추가
        ]
        
        last_start_idx = -1
        
        # 모든 응답 패턴의 시작 위치 찾기
        for pattern in response_patterns:
            for match in re.finditer(pattern, content):
                if match.start() > last_start_idx:
                    last_start_idx = match.start()
        
        if last_start_idx == -1:
            return content  # 패턴 없으면 전체 반환
        
        return content[last_start_idx:]
    
    def parse_game_response(self, content: str) -> Optional[GameResponse]:
        """
        게임 응답을 파싱하여 구조화된 데이터로 변환
        
        Args:
            content: 대화 내용 (여러 응답 포함 가능)
            
        Returns:
            GameResponse: 파싱된 응답 또는 None
        """
        # 마지막 응답만 추출
        last_response = self.get_last_response(content)
        
        result = UpgradeResult.UNKNOWN
        current_level = -1
        previous_level = None
        used_gold = 0
        remaining_gold = 0
        
        # 1. 강화 결과 판단
        if '〖✨강화 성공✨' in last_response:
            result = UpgradeResult.SUCCESS
            # 성공 패턴: +X → +Y
            success_pattern = r'\+(\d+)\s*→\s*\+(\d+)'
            match = re.search(success_pattern, last_response)
            if match:
                previous_level = int(match.group(1))
                current_level = int(match.group(2))
                
        elif '〖💦강화 유지💦〗' in last_response:
            result = UpgradeResult.MAINTAIN
            # 유지 패턴: 『[+X] ...』
            maintain_pattern = r'『\[\+(\d+)\]'
            match = re.search(maintain_pattern, last_response)
            if match:
                current_level = int(match.group(1))
                previous_level = current_level
                
        elif '〖💥강화 파괴💥〗' in last_response:
            result = UpgradeResult.DESTROY
            # 파괴 시 레벨은 0으로 리셋
            current_level = 0
            previous_level = None
        
        elif '〖검 판매〗' in last_response:
            result = UpgradeResult.SELL
            # 판매 후 새 검은 +0
            current_level = 0
            previous_level = None
            # 획득 골드 추출: 💶획득 골드: +XXG
            earn_pattern = r'💶획득\s*골드[:：]\s*\+?([\d,]+)\s*G'
            earn_match = re.search(earn_pattern, last_response)
            if earn_match:
                used_gold = -int(earn_match.group(1).replace(',', ''))  # 음수로 저장 (획득)
            # 현재 보유 골드 추출
            current_gold_pattern = r'💰현재\s*보유\s*골드[:：]\s*([\d,]+)\s*G'
            current_match = re.search(current_gold_pattern, last_response)
            if current_match:
                remaining_gold = int(current_match.group(1).replace(',', ''))
                return GameResponse(
                    result=result,
                    current_level=current_level,
                    previous_level=previous_level,
                    used_gold=used_gold,
                    remaining_gold=remaining_gold
                )
        
        # 2. 사용 골드 추출: 💸사용 골드: -X,XXXG
        used_pattern = r'💸사용\s*골드[:：]\s*-?([\d,]+)\s*G'
        used_match = re.search(used_pattern, last_response)
        if used_match:
            used_gold = int(used_match.group(1).replace(',', ''))
        
        # 3. 남은 골드 추출
        remaining_gold = self.extract_remaining_gold(last_response)
        if remaining_gold == -1:
            remaining_gold = 0
        
        # 유효한 응답인지 확인
        if result == UpgradeResult.UNKNOWN:
            return None
        
        return GameResponse(
            result=result,
            current_level=current_level,
            previous_level=previous_level,
            used_gold=used_gold,
            remaining_gold=remaining_gold
        )

