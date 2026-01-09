#!/usr/bin/env python3
"""
자동 검키우기
macOS용 카카오톡 게임 자동화 프로그램
"""

from gui import AutomationGUI


def main():
    """메인 진입점"""
    print("자동 검키우기")
    print("=" * 60)
    print("주의사항:")
    print("1. macOS 시스템 환경설정에서 권한 허용 필요")
    print("   - 손쉬운 사용 (Accessibility)")
    print("   - 화면 녹화 (Screen Recording)")
    print("2. 카카오톡 대화창이 열려 있어야 합니다")
    print("=" * 60)
    print()
    
    # GUI 실행
    app = AutomationGUI()
    app.run()


if __name__ == "__main__":
    main()

