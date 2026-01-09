#!/usr/bin/env python3
"""
설치 및 환경 테스트 스크립트
"""

import sys
import subprocess


def check_python_version():
    """Python 버전 확인"""
    print("1. Python 버전 확인...")
    version = sys.version_info
    print(f"   ✓ Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("   ✗ Python 3.8 이상이 필요합니다")
        return False
    return True


def check_tesseract():
    """Tesseract 설치 확인"""
    print("\n2. Tesseract OCR 확인...")
    try:
        result = subprocess.run(
            ['tesseract', '--version'],
            capture_output=True,
            text=True
        )
        version_line = result.stdout.split('\n')[0]
        print(f"   ✓ {version_line}")
        return True
    except FileNotFoundError:
        print("   ✗ Tesseract가 설치되지 않았습니다")
        print("   → brew install tesseract tesseract-lang")
        return False


def check_dependencies():
    """Python 패키지 확인"""
    print("\n3. Python 패키지 확인...")
    packages = [
        'pyautogui',
        'pytesseract',
        'PIL',
        'Quartz'
    ]
    
    all_installed = True
    for package in packages:
        try:
            if package == 'PIL':
                __import__('PIL')
            else:
                __import__(package)
            print(f"   ✓ {package}")
        except ImportError:
            print(f"   ✗ {package} (미설치)")
            all_installed = False
    
    if not all_installed:
        print("\n   → pip install -r requirements.txt")
    
    return all_installed


def check_permissions():
    """macOS 권한 안내"""
    print("\n4. macOS 권한 확인...")
    print("   다음 권한이 필요합니다:")
    print("   • 손쉬운 사용 (Accessibility)")
    print("   • 화면 녹화 (Screen Recording)")
    print("\n   시스템 환경설정 → 보안 및 개인정보 보호에서 확인하세요")


def test_window_manager():
    """윈도우 관리자 테스트"""
    print("\n5. 윈도우 관리자 테스트...")
    try:
        from src.window_manager import WindowManager
        wm = WindowManager()
        window = wm.find_kakao_window()
        
        if window:
            print(f"   ✓ 카카오톡 윈도우 발견: {window['name']}")
        else:
            print("   ⚠ 카카오톡 대화창을 찾을 수 없습니다")
            print("   (대화창을 열고 다시 시도하세요)")
        
        return True
    except Exception as e:
        print(f"   ✗ 오류: {e}")
        return False


def test_ocr():
    """OCR 테스트"""
    print("\n6. OCR 테스트...")
    try:
        import pytesseract
        from PIL import Image
        import pyautogui
        
        # 화면 일부 캡처 및 OCR 테스트
        screenshot = pyautogui.screenshot(region=(0, 0, 100, 100))
        text = pytesseract.image_to_string(screenshot, lang='kor+eng')
        
        print("   ✓ OCR 테스트 성공")
        return True
    except Exception as e:
        print(f"   ✗ OCR 오류: {e}")
        return False


def main():
    """메인 테스트"""
    print("=" * 60)
    print("카카오톡 자동화 프로그램 - 환경 테스트")
    print("=" * 60)
    
    results = []
    results.append(check_python_version())
    results.append(check_tesseract())
    results.append(check_dependencies())
    check_permissions()
    
    if all(results):
        results.append(test_window_manager())
        results.append(test_ocr())
    
    print("\n" + "=" * 60)
    if all(results):
        print("✓ 모든 테스트 통과! 프로그램을 실행할 준비가 되었습니다.")
        print("\n실행 방법:")
        print("  python src/main.py")
    else:
        print("✗ 일부 테스트 실패. 위의 지침을 따라 설치를 완료하세요.")
    print("=" * 60)


if __name__ == "__main__":
    main()

