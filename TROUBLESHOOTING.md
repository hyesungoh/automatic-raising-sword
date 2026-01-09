# 문제 해결 가이드

이 문서는 카카오톡 자동화 프로그램 사용 중 발생할 수 있는 일반적인 문제와 해결 방법을 다룹니다.

## 설치 문제

### 1. pyobjc 설치 실패

**오류 메시지**:
```
ERROR: Failed building wheel for pyobjc-framework-Quartz
```

**해결 방법**:

```bash
# Xcode Command Line Tools 설치
xcode-select --install

# pip 업그레이드
pip install --upgrade pip setuptools wheel

# 개별 설치
pip install pyobjc-core
pip install pyobjc-framework-Quartz
```

### 2. Pillow 설치 오류

**해결 방법**:

```bash
# libjpeg 등 이미지 라이브러리 설치
brew install libjpeg libtiff little-cms2 openjpeg webp

# Pillow 재설치
pip uninstall Pillow
pip install Pillow
```

## 권한 문제

### 1. 키보드 입력이 작동하지 않음

**증상**: 프로그램은 실행되지만 키 입력이 카카오톡에 전달되지 않음

**원인**: 손쉬운 사용 권한 없음

**해결 방법**:

1. **시스템 환경설정** → **보안 및 개인정보 보호** 열기
2. 왼쪽 메뉴에서 **손쉬운 사용** 선택
3. 🔒 자물쇠 클릭하여 잠금 해제 (관리자 비밀번호 입력)
4. 다음 중 하나를 추가:
   - **Terminal** (터미널에서 실행하는 경우)
   - **Python** (직접 Python 실행하는 경우)
   - **iTerm2** (iTerm 사용하는 경우)
5. 터미널 **완전히 종료** 후 재시작
6. 프로그램 다시 실행

**확인 방법**:
```bash
# 권한 테스트
python3 -c "import pyautogui; pyautogui.press('space')"
```

### 2. 화면 캡처/클립보드가 작동하지 않음

**증상**: 클립보드 내용이 비어 있거나 복사되지 않음

**원인**: 화면 녹화 권한 없음 또는 클립보드 접근 권한 없음

**해결 방법**:

1. **시스템 환경설정** → **보안 및 개인정보 보호**
2. 왼쪽 메뉴에서 **화면 녹화** 선택
3. 🔒 자물쇠 클릭하여 잠금 해제
4. **Terminal** (또는 사용 중인 앱) 체크박스 활성화
5. 터미널 재시작

**확인 방법**:
```bash
# 화면 캡처 테스트
python3 -c "import pyautogui; img = pyautogui.screenshot(); img.save('test.png'); print('저장됨: test.png')"
```

### 3. "Operation not permitted" 오류

**해결 방법**:

macOS Catalina 이상에서는 전체 디스크 접근 권한이 필요할 수 있습니다:

1. **시스템 환경설정** → **보안 및 개인정보 보호**
2. **전체 디스크 접근 권한** 선택
3. Terminal 추가

## 실행 문제

### 1. "카카오톡 대화창을 찾을 수 없습니다"

**원인**: 
- 카카오톡이 실행되지 않음
- 대화창이 열려 있지 않음
- 윈도우 감지 실패

**해결 방법**:

1. 카카오톡 실행 확인
2. 대화방 **명시적으로** 열기 (최소화 해제)
3. 대화방 제목이 표시되는지 확인

**디버그**:

터미널에서 카카오톡 프로세스 확인:

```bash
ps aux | grep -i kakao
```

또는 `src/window_manager.py`에 디버그 코드 추가:

```python
def find_kakao_window(self):
    window_list = CGWindowListCopyWindowInfo(
        kCGWindowListOptionAll,
        kCGNullWindowID
    )
    
    # 모든 윈도우 출력
    print("발견된 윈도우:")
    for window in window_list:
        owner = window.get('kCGWindowOwnerName', '')
        name = window.get('kCGWindowName', '')
        if owner or name:
            print(f"  - Owner: {owner}, Name: {name}")
    
    # 기존 코드...
```

### 2. 윈도우 포커스 실패

**증상**: 대화창을 찾지만 포커스되지 않음

**해결 방법**:

수동으로 카카오톡 대화창을 클릭한 후 프로그램 시작

또는 `src/window_manager.py`에서 다른 방식 시도:

```python
def focus_window(self, window_name: str) -> bool:
    try:
        # 방법 1: 직접 활성화
        script = f'''
        tell application "KakaoTalk" to activate
        delay 0.5
        '''
        
        # 방법 2: 윈도우 이름으로 포커스
        # script = f'''
        # tell application "System Events"
        #     tell process "KakaoTalk"
        #         set frontmost to true
        #         click window "{window_name}"
        #     end tell
        # end tell
        # '''
        
        subprocess.run(['osascript', '-e', script], check=True)
        return True
    except Exception as e:
        print(f"포커스 실패: {e}")
        return False
```

### 3. 키 입력이 다른 곳에 들어감

**원인**: 포커스가 대화창 입력창이 아닌 다른 요소에 있음

**해결 방법**:

1. 시작 전 **수동으로** 입력창 클릭
2. `src/automation.py`에서 대기 시간 증가:

```python
# 윈도우 포커스 후
time.sleep(1.0)  # 0.5에서 1.0으로 증가

# 명령 전송 전에 입력창 클릭 (좌표 조정 필요)
pyautogui.click(window_x + window_width // 2, window_y + window_height - 50)
time.sleep(0.3)
```

## 클립보드 문제

### 1. 클립보드 복사가 작동하지 않음

**원인**:
- 화면 녹화 권한 없음
- 클릭 위치가 잘못됨
- 카카오톡 대화창이 포커스되지 않음

**해결 방법**:

**단계 1**: 권한 확인

```bash
# 클립보드 테스트
python3 -c "import pyperclip; pyperclip.copy('test'); print(pyperclip.paste())"
```

**단계 2**: 클릭 위치 조정

`src/config.py`:

```python
CHAT_CLICK_RATIO = {
    'x_ratio': 0.5,      # 가로 중앙
    'y_ratio': 0.3       # 더 위쪽 (0.42 → 0.3)
}
```

**단계 3**: 콘솔 출력 확인

프로그램 실행 시 "[클립보드 내용 시작]" 부분을 확인하세요.
내용이 비어있으면 클립보드 복사가 실패한 것입니다.

### 2. 화면 변화가 감지되지 않음

**증상**: 메시지가 왔는데도 "화면 변화 없음" 출력

**해결 방법**:

`src/config.py`:

```python
# 임계값을 낮춰서 더 민감하게 감지
SCREEN_CHANGE_THRESHOLD = 1000  # 2000에서 1000으로
```

### 3. 골드가 인식되지 않음

**증상**: "골드 정보 없음" 메시지 출력

**원인**:
- 골드 형식이 다름
- 골드가 대화에 표시되지 않음

**해결 방법**:

**단계 1**: 콘솔에서 클립보드 내용 확인

프로그램 실행 시 클립보드 내용에 골드 정보가 있는지 확인하세요.

**단계 2**: 골드 형식 확인

기본 형식: `💰남은 골드: 123,456G`

다른 형식이면 `src/clipboard_manager.py`의 정규식 수정:

```python
def extract_remaining_gold(self, content: str) -> int:
    # 패턴 수정
    pattern = r'골드[:：]\s*([\d,]+)'  # 더 유연한 패턴
    matches = re.findall(pattern, content)
    # ...
```

**단계 3**: 골드 기능 비활성화

골드 정보가 없으면 GUI에서 "최소 골드"를 0으로 설정하세요.

## 성능 문제

### 1. 프로그램이 매우 느림

**해결 방법**:

1. 화면 체크 간격 증가
2. 화면 감지 영역 최소화
3. 다른 앱 종료
4. Activity Monitor에서 CPU 사용률 확인

`src/config.py`:

```python
SCREEN_CHECK_INTERVAL = 0.5  # 0.3에서 0.5로
```

### 2. 메모리 누수

**증상**: 시간이 지날수록 메모리 사용량 증가

**해결 방법**:

`src/screen_monitor.py`:

```python
def reset(self):
    """마지막 스크린샷 초기화"""
    if self.last_screenshot:
        self.last_screenshot.close()  # 명시적으로 메모리 해제
    self.last_screenshot = None
```

주기적으로 `reset()` 호출하도록 수정할 수 있습니다.

## 기타 문제

### 1. GUI가 응답하지 않음

**원인**: 메인 스레드 블로킹

**해결 방법**: 이미 별도 스레드에서 실행 중이므로, 문제가 지속되면:

```python
# src/gui.py
self.thread = threading.Thread(target=self.run_automation, daemon=True)
self.thread.start()
```

### 2. 프로그램이 즉시 종료됨

**해결 방법**:

터미널에서 실행하여 오류 메시지 확인:

```bash
python src/main.py 2>&1 | tee error.log
```

### 3. 특정 키가 입력되지 않음

**문제**: '/' 키가 입력 안 됨

**해결 방법**:

`src/automation.py`:

```python
def send_command(self):
    # 방법 1: typewrite 사용
    pyautogui.typewrite(['/'])
    
    # 방법 2: 키코드 사용
    # pyautogui.press('slash')
    
    # 방법 3: 직접 입력
    # pyautogui.keyDown('/')
    # time.sleep(0.05)
    # pyautogui.keyUp('/')
```

## 로그 및 디버깅

### 상세 로그 활성화

`src/automation.py`에 로깅 추가:

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('automation.log'),
        logging.StreamHandler()
    ]
)

# 사용
logging.debug("윈도우 찾기 시작")
logging.info(f"발견: {window['name']}")
logging.error(f"오류: {e}")
```

### 스크린샷 저장

디버깅을 위해 각 단계마다 스크린샷 저장:

```python
# src/automation.py
def run(self):
    # ...
    screenshot = pyautogui.screenshot()
    screenshot.save(f'debug_step_{iteration}.png')
```

## 도움 요청

위의 해결 방법으로도 문제가 해결되지 않으면:

1. `python test_setup.py` 실행 결과 공유
2. 오류 메시지 전체 복사
3. macOS 버전 확인: `sw_vers`
4. Python 버전 확인: `python3 --version`
5. 설치된 패키지 확인: `pip list`

이 정보와 함께 문의하세요.

