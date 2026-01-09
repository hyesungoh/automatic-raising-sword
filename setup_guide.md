# 설치 가이드

## 1. 시스템 요구사항

- macOS 10.14 이상
- Python 3.11 이상 (Tk 8.6 포함)
- Homebrew (권장)

## 2. Python 의존성 설치

### 방법 1: pip 사용 (기본)

```bash
cd /Users/ohyeseong/Documents/kakao-repeater
pip install -r requirements.txt
```

### 방법 2: Poetry 사용 (권장)

```bash
# Poetry 설치 (없는 경우)
curl -sSL https://install.python-poetry.org | python3 -

# 프로젝트 설정
cd /Users/ohyeseong/Documents/kakao-repeater
poetry init -n
poetry add pyautogui pytesseract pillow pyobjc-framework-quartz

# 의존성 설치
poetry install

# 실행
poetry run python src/main.py
```

### 방법 3: 가상환경 사용

```bash
cd /Users/ohyeseong/Documents/kakao-repeater

# 가상환경 생성
python3 -m venv venv

# 가상환경 활성화
source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt

# 실행
python src/main.py
```

## 4. macOS 권한 설정 ⚠️ 중요

프로그램이 제대로 작동하려면 다음 권한을 허용해야 합니다:

### 4.1 손쉬운 사용 (Accessibility) 권한

1. **시스템 환경설정** 열기
2. **보안 및 개인정보 보호** 클릭
3. 왼쪽 메뉴에서 **손쉬운 사용** 선택
4. 왼쪽 하단의 🔒 자물쇠 클릭하여 잠금 해제
5. **Terminal** (또는 **Python**) 체크박스 활성화

### 4.2 화면 녹화 (Screen Recording) 권한

1. **시스템 환경설정** 열기
2. **보안 및 개인정보 보호** 클릭
3. 왼쪽 메뉴에서 **화면 녹화** 선택
4. 왼쪽 하단의 🔒 자물쇠 클릭하여 잠금 해제
5. **Terminal** (또는 **Python**) 체크박스 활성화

**참고**: 권한을 추가한 후 터미널을 재시작해야 합니다.

## 5. 프로그램 실행

```bash
cd /Users/ohyeseong/Documents/kakao-repeater
python src/main.py
```

또는 실행 권한 부여 후:

```bash
chmod +x src/main.py
./src/main.py
```

## 6. 사용 방법

1. **카카오톡 대화창 열기**
   - 자동화할 대화방을 열어두세요

2. **프로그램 실행**
   - `python src/main.py` 실행

3. **설정 입력**
   - 찾을 텍스트: 상대방 메시지에서 찾을 키워드 (예: "완료", "OK")
   - 응답 대기 시간: 각 시도 후 대기할 시간 (초)

4. **시작 버튼 클릭**
   - 자동화가 시작됩니다
   - 카카오톡 창이 자동으로 포커스됩니다

5. **자동 중지**
   - 타겟 텍스트가 감지되면 자동으로 중지됩니다

6. **수동 중지**
   - 필요시 "중지" 버튼을 클릭하세요

## 7. 문제 해결

### 문제: "카카오톡 대화창을 찾을 수 없습니다"

**해결책**:
- 카카오톡이 실행 중인지 확인
- 대화방이 열려 있는지 확인
- 카카오톡이 최소화되지 않았는지 확인

### 문제: 키 입력이 작동하지 않음

**해결책**:
- macOS 손쉬운 사용 권한 확인
- 터미널 재시작
- 카카오톡 창이 활성화되어 있는지 확인

### 문제: 텍스트를 인식하지 못함

**해결책**:
- 콘솔에서 "[클립보드 내용 시작]" 부분 확인
- `src/config.py`에서 `CHAT_CLICK_RATIO` 값 조정
- 화면 변화 감지가 제대로 작동하는지 확인
- 디버그 이미지 저장:
  ```python
  # src/automation.py의 run() 메서드에서
  self.screen_monitor.save_debug_image(chat_x, chat_y, chat_width, chat_height)
  ```

### 문제: 프로그램이 너무 빠르거나 느림

**해결책**:
- `src/config.py`에서 다음 값 조정:
  - `SCREEN_CHECK_INTERVAL`: 화면 체크 간격 (기본 0.3초)
  - `KEY_DELAY`: 키 입력 간 딜레이 (기본 0.1초)

## 8. 고급 설정

### 채팅 영역 조정

`src/config.py` 파일에서 채팅 영역 비율을 조정할 수 있습니다:

```python
CHAT_AREA_RATIO = {
    'x_offset': 0.05,    # 좌측에서 5% 떨어진 곳부터
    'y_offset': 0.1,     # 상단에서 10% 떨어진 곳부터
    'width_ratio': 0.9,  # 윈도우 너비의 90%
    'height_ratio': 0.7  # 윈도우 높이의 70% (입력창 제외)
}
```

### 클릭 위치 조정

클립보드 복사를 위한 클릭 위치를 조정할 수 있습니다:

```python
CHAT_CLICK_RATIO = {
    'x_ratio': 0.5,      # 채팅 영역 가로 중앙 (50%)
    'y_ratio': 0.42      # 채팅 영역 세로 위치 (42%)
}

INPUT_CLICK_RATIO = {
    'x_ratio': 0.5,      # 윈도우 가로 중앙 (50%)
    'y_ratio': 0.92      # 윈도우 세로 하단 (92%)
}
```

### 화면 변화 감지 설정

화면 변화 감지 민감도를 조정할 수 있습니다:

```python
SCREEN_CHECK_INTERVAL = 0.3      # 체크 간격 (초)
SCREEN_CHANGE_THRESHOLD = 2000   # 픽셀 차이 임계값
```

## 9. 안전 기능

- **FAILSAFE**: 마우스를 화면 왼쪽 상단 모서리로 이동하면 즉시 중지됩니다
- **수동 중지**: GUI의 "중지" 버튼으로 언제든 중지 가능
- **권한 확인**: 필요한 권한이 없으면 오류 메시지 표시

## 10. 개발자 정보

디버그 로그를 보려면:

```bash
python src/main.py 2>&1 | tee log.txt
```

테스트용 간단한 실행:

```python
# test.py
from src.automation import KakaoAutomation

automation = KakaoAutomation("완료", wait_interval=5)
automation.run()
```

