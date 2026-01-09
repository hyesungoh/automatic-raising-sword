import subprocess
import time
from typing import Optional
from Quartz import (
    CGWindowListCopyWindowInfo,
    kCGWindowListOptionAll,
    kCGNullWindowID,
)


class WindowManager:
    """macOS 윈도우 관리 클래스"""
    
    def find_kakao_window(self) -> Optional[dict]:
        """
        카카오톡 대화창 찾기
        
        Returns:
            dict: 윈도우 정보 (id, name, bounds 등) 또는 None
        """
        try:
            window_list = CGWindowListCopyWindowInfo(
                kCGWindowListOptionAll,
                kCGNullWindowID
            )
        except Exception as e:
            print(f"⚠️  윈도우 리스트 가져오기 실패: {e}")
            return None
        
        # 카카오톡 윈도우들을 크기 순으로 정렬 (큰 것이 대화창일 가능성 높음)
        kakao_windows = []
        
        for window in window_list:
            window_name = window.get('kCGWindowName', '')
            window_owner = window.get('kCGWindowOwnerName', '')
            
            # 카카오톡 윈도우 찾기
            if 'KakaoTalk' in window_owner or '카카오톡' in window_owner:
                bounds = window.get('kCGWindowBounds', {})
                width = int(bounds.get('Width', 0))
                height = int(bounds.get('Height', 0))
                
                # 너무 작은 윈도우 제외 (최소 300x300)
                if width >= 300 and height >= 300:
                    kakao_windows.append({
                        'id': window.get('kCGWindowNumber'),
                        'name': window_name if window_name else '카카오톡',
                        'owner': window_owner,
                        'x': int(bounds.get('X', 0)),
                        'y': int(bounds.get('Y', 0)),
                        'width': width,
                        'height': height,
                        'area': width * height
                    })
        
        if not kakao_windows:
            return None
        
        # 가장 큰 윈도우 반환 (대화창일 가능성이 높음)
        largest_window = max(kakao_windows, key=lambda w: w['area'])
        del largest_window['area']  # area 키 제거
        return largest_window
    
    def focus_window(self, window_name: str) -> bool:
        """
        특정 윈도우 포커스 (AppleScript 사용)
        
        Args:
            window_name: 윈도우 이름
            
        Returns:
            bool: 성공 여부
        """
        try:
            # AppleScript로 카카오톡 활성화
            script = f'''
            tell application "System Events"
                set frontmost of process "KakaoTalk" to true
            end tell
            '''
            
            subprocess.run(
                ['osascript', '-e', script],
                check=True,
                capture_output=True
            )
            
            time.sleep(0.3)
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"윈도우 포커스 실패: {e}")
            return False
    
    def get_window_bounds(self, window_info: dict) -> tuple:
        """
        윈도우 좌표 반환
        
        Args:
            window_info: find_kakao_window()에서 반환된 윈도우 정보
            
        Returns:
            tuple: (x, y, width, height)
        """
        return (
            window_info['x'],
            window_info['y'],
            window_info['width'],
            window_info['height']
        )

