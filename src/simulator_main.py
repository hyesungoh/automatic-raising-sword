#!/usr/bin/env python3
"""
전략 시뮬레이터
확률 기반 시뮬레이션으로 강화 전략을 빠르게 검증합니다.
"""

from simulator_gui import SimulatorGUI


def main():
    """메인 진입점"""
    print("전략 시뮬레이터")
    print("=" * 60)
    print("확률 기반 시뮬레이션으로 전략 효과를 빠르게 검증합니다.")
    print("=" * 60)
    print()
    
    # GUI 실행
    app = SimulatorGUI()
    app.run()


if __name__ == "__main__":
    main()

