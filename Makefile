.PHONY: help install test run clean

help:
	@echo "카카오톡 자동 응답 대기 - Make 명령어"
	@echo ""
	@echo "사용 가능한 명령어:"
	@echo "  make install    - 의존성 설치"
	@echo "  make test       - 환경 테스트"
	@echo "  make run        - 프로그램 실행"
	@echo "  make clean      - 캐시 및 임시 파일 삭제"

install:
	@echo "Tesseract 설치 확인..."
	@which tesseract || (echo "Tesseract를 설치하세요: brew install tesseract tesseract-lang" && exit 1)
	@echo "Python 패키지 설치..."
	pip install -r requirements.txt
	@echo "✓ 설치 완료"

test:
	@echo "환경 테스트 실행..."
	/opt/homebrew/bin/python3.11 test_setup.py

run:
	@echo "프로그램 실행..."
	/opt/homebrew/bin/python3.11 src/main.py

clean:
	@echo "캐시 및 임시 파일 삭제..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "debug.png" -delete
	@echo "✓ 정리 완료"

