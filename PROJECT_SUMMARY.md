# 프로젝트 요약

## 📋 프로젝트 정보

**이름**: 카카오톡 자동 응답 대기 프로그램  
**버전**: 2.0.0  
**플랫폼**: macOS  
**언어**: Python 3.11+

## 🎯 주요 기능

1. **자동 키 입력**: 카카오톡 대화창에 '/' → Enter → Enter 자동 입력
2. **화면 변화 감지**: 새 메시지 도착 시에만 확인 (효율적)
3. **클립보드 기반 텍스트 확인**: 실제 대화 내용을 복사하여 정확하게 확인
4. **조건부 중지**: 특정 텍스트 또는 골드 부족 시 자동 중지
5. **골드 모니터링**: 남은 골드 추출 및 최소값 이하 확인
6. **GUI 인터페이스**: 간편한 Tkinter 기반 GUI

## 📂 프로젝트 구조

```
kakao-repeater/
├── src/                      # 소스 코드
│   ├── __init__.py          # 패키지 초기화
│   ├── config.py            # 설정 상수
│   ├── window_manager.py    # macOS 윈도우 관리
│   ├── screen_monitor.py    # 화면 변화 감지
│   ├── clipboard_manager.py # 클립보드 관리 및 텍스트 확인
│   ├── automation.py        # 메인 자동화 로직
│   ├── gui.py               # Tkinter GUI
│   └── main.py              # 진입점
├── requirements.txt         # Python 의존성
├── pyproject.toml          # Poetry 설정 (선택사항)
├── test_setup.py           # 환경 테스트 스크립트
├── Makefile                # Make 명령어
├── .gitignore              # Git 제외 파일
├── .editorconfig           # 에디터 설정
├── .python-version         # Python 버전
├── README.md               # 프로젝트 개요
├── QUICKSTART.md           # 빠른 시작
├── PERMISSIONS.md          # 권한 설정 가이드
├── setup_guide.md          # 상세 설치 가이드
├── USAGE.md                # 사용 방법
├── TROUBLESHOOTING.md      # 문제 해결
├── CHANGELOG.md            # 변경 이력
├── MIGRATION.md            # 마이그레이션 가이드
└── COMPLETION_REPORT.md    # 완성 보고서
```

## 🛠 기술 스택

### 핵심 라이브러리
- **pyautogui**: 키보드/마우스 자동화, 화면 캡처
- **pyperclip**: 클립보드 관리 (텍스트 복사/붙여넣기)
- **Pillow (PIL)**: 이미지 처리 및 화면 변화 비교
- **pyobjc-framework-Quartz**: macOS 윈도우 관리
- **tkinter**: GUI (Python 표준 라이브러리)

## 🚀 설치 및 실행

### 빠른 시작

```bash
# 1. Python 패키지 설치
cd /Users/ohyeseong/Documents/kakao-repeater
pip install -r requirements.txt

# 2. macOS 권한 설정
# 시스템 환경설정 → 보안 및 개인정보 보호
# - 손쉬운 사용: Terminal 추가
# - 화면 녹화: Terminal 추가

# 3. 실행
python src/main.py
```

### Make 명령어

```bash
make install    # 의존성 설치
make test       # 환경 테스트
make run        # 프로그램 실행
make clean      # 캐시 정리
```

## 📖 사용 방법

1. 카카오톡 대화창 열기
2. 프로그램 실행: `python src/main.py`
3. GUI에서 설정:
   - **찾을 텍스트**: 감지할 키워드 (예: "완료")
   - **최소 골드**: 이 값 이하면 중지 (0이면 비활성화)
   - **응답 대기 시간**: 각 시도 후 대기 시간 (초)
4. **시작** 버튼 클릭
5. 자동 실행 (타겟 텍스트 발견 또는 골드 부족 시 자동 중지)

## 🔧 설정 커스터마이징

### 채팅 영역 설정

`src/config.py`:

```python
CHAT_AREA_RATIO = {
    'x_offset': 0.05,    # 좌측 여백
    'y_offset': 0.1,     # 상단 여백
    'width_ratio': 0.9,  # 너비 비율
    'height_ratio': 0.7  # 높이 비율
}
```

### 화면 체크 간격

```python
SCREEN_CHECK_INTERVAL = 0.3  # 초 단위 (더 크게 = 느리지만 CPU 절약)
SCREEN_CHANGE_THRESHOLD = 2000  # 픽셀 차이 임계값
```

### 키 입력 속도

```python
KEY_DELAY = 0.1  # 초 단위 (더 크게 = 느리지만 안정적)
```

## 🎨 주요 알고리즘

### 1. 윈도우 찾기 및 포커스

```python
1. CGWindowListCopyWindowInfo()로 모든 윈도우 검색
2. "KakaoTalk" 프로세스의 대화창 필터링
3. AppleScript로 윈도우 활성화
```

### 2. 화면 변화 감지 및 클립보드 확인

```python
1. 기준 화면 캡처
2. 0.3초마다 현재 화면 캡처 및 비교
3. 픽셀 차이가 임계값 초과 시 → 새 메시지 도착
4. 채팅 영역 클릭 → Cmd+A → Cmd+C
5. 클립보드에서 텍스트 가져오기
6. 타겟 텍스트 및 골드 확인
```

### 3. 자동화 루프

```python
while is_running:
    1. '/' → Enter → Enter 입력
    2. 화면 변화 감지 대기 (최대 wait_interval 초)
    3. 화면 변화 감지 시:
       - 클립보드로 대화 복사
       - 타겟 텍스트 확인
       - 골드 확인 (설정 시)
    4. 중지 조건 충족 시 종료
    5. 없으면 반복
```

## 🔒 보안 및 안전

- **FAILSAFE**: 마우스를 화면 모서리로 이동하면 즉시 중지
- **로컬 실행**: 모든 작업이 로컬에서 실행, 외부 서버 통신 없음
- **권한 기반**: macOS 권한 시스템을 통한 안전한 접근
- **오픈 소스**: 코드 검토 가능

## 📊 성능 특성

- **OCR 속도**: 약 200-500ms per check (이미지 크기에 따라 다름)
- **메모리 사용**: 약 100-200MB
- **CPU 사용**: OCR 시 10-30% (간헐적)

## 🐛 알려진 제한사항

1. **단일 대화창**: 한 번에 하나의 대화창만 처리 가능
2. **키보드 점유**: 실행 중 키보드 사용 시 간섭 가능
3. **화면 가시성**: 대화창이 다른 창에 가려지면 작동 불가
4. **클립보드 사용**: 실행 중 클립보드 내용이 자동으로 변경됨 (종료 후 복원)

## 📝 향후 개선 가능 사항

- [ ] 다중 대화창 지원
- [ ] 키보드 입력 커스터마이징 UI
- [ ] 클릭 위치 시각적 선택 도구
- [ ] 로그 파일 자동 생성
- [ ] 스케줄링 기능
- [ ] 윈도우 버전 포팅
- [ ] 정규식 기반 텍스트 매칭

## 📚 문서

- **README.md**: 프로젝트 개요
- **QUICKSTART.md**: 1분 안에 시작하기
- **setup_guide.md**: 상세 설치 가이드
- **USAGE.md**: 사용 방법 및 고급 기능
- **TROUBLESHOOTING.md**: 문제 해결 가이드

## 🧪 테스트

환경 테스트:
```bash
python test_setup.py
```

구문 검사:
```bash
python3 -c "import ast; import sys; files=['src/__init__.py','src/config.py','src/window_manager.py','src/ocr_detector.py','src/automation.py','src/gui.py','src/main.py']; [ast.parse(open(f).read()) for f in files]; print('✓ 모든 파일 구문 검사 통과')"
```

## 📧 지원

문제가 발생하면:
1. `TROUBLESHOOTING.md` 확인
2. `python test_setup.py` 실행
3. 오류 로그 수집
4. 이슈 생성 (해당하는 경우)
