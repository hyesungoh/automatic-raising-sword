import pyautogui
from PIL import ImageChops, Image
from typing import Optional


class ScreenMonitor:
    """화면 변화 감지 클래스"""
    
    def __init__(self):
        """초기화"""
        self.last_screenshot: Optional[Image.Image] = None
        
    def capture_area(self, x: int, y: int, width: int, height: int) -> Image.Image:
        """
        지정된 영역 캡처
        
        Args:
            x, y: 캡처 영역 시작 좌표
            width, height: 캡처 영역 크기
            
        Returns:
            PIL Image 객체
        """
        screenshot = pyautogui.screenshot(region=(x, y, width, height))
        return screenshot
        
    def has_screen_changed(self, x: int, y: int, width: int, height: int, threshold: int = 1000) -> bool:
        """
        화면 변화 감지
        
        Args:
            x, y: 캡처 영역 시작 좌표
            width, height: 캡처 영역 크기
            threshold: 변화 감지 임계값 (픽셀 차이의 합)
            
        Returns:
            bool: 화면이 변했으면 True
        """
        # 현재 화면 캡처
        current = self.capture_area(x, y, width, height)
        
        # 첫 번째 캡처인 경우
        if self.last_screenshot is None:
            self.last_screenshot = current
            return False
        
        # 이미지 차이 계산
        try:
            diff = ImageChops.difference(self.last_screenshot, current)
            
            # 픽셀 차이의 총합 계산
            # getdata()는 모든 픽셀의 RGB 값을 반환
            diff_sum = sum(sum(pixel) if isinstance(pixel, tuple) else pixel 
                          for pixel in diff.getdata())
            
            # 임계값보다 크면 변화가 있다고 판단
            if diff_sum > threshold:
                self.last_screenshot = current
                return True
            
            return False
            
        except Exception as e:
            print(f"⚠️  화면 비교 오류: {e}")
            self.last_screenshot = current
            return False
    
    def reset(self):
        """마지막 스크린샷 초기화"""
        if self.last_screenshot:
            self.last_screenshot.close()
        self.last_screenshot = None
    
    def save_debug_image(self, x: int, y: int, width: int, height: int, filename: str = "screen_debug.png"):
        """
        디버깅용 캡처 이미지 저장
        
        Args:
            x, y: 캡처 영역 시작 좌표
            width, height: 캡처 영역 크기
            filename: 저장할 파일명
        """
        image = self.capture_area(x, y, width, height)
        image.save(filename)
        print(f"디버그 이미지 저장: {filename}")

