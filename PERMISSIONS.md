# macOS 권한 설정 가이드

이 프로그램이 제대로 작동하려면 macOS에서 다음 권한을 허용해야 합니다.

---

## 📋 필요한 권한 목록

### ✅ 필수 권한
1. **손쉬운 사용 (Accessibility)** - 키보드 제어 및 마우스 클릭
2. **화면 녹화 (Screen Recording)** - 화면 캡처 및 클립보드 접근

---

## 🔧 권한 설정 방법

### 1. 손쉬운 사용 (Accessibility) 권한

#### 왜 필요한가요?
- 키보드 자동 입력 (`/` → Enter → Enter)
- 단축키 실행 (Cmd+A, Cmd+C)
- 마우스 클릭 (채팅 영역, 입력창)
- 카카오톡 윈도우 제어

#### 설정 방법

1. **시스템 환경설정** 열기
   - 🍎 Apple 메뉴 → 시스템 환경설정
   - 또는 Spotlight (Cmd+Space)에서 "시스템 환경설정" 검색

2. **보안 및 개인정보 보호** 클릭
   
3. 왼쪽 사이드바에서 **손쉬운 사용** 선택

4. 🔒 **자물쇠 아이콘** 클릭
   - 관리자 비밀번호 입력 필요

5. 다음 중 하나를 추가:
   - ✅ **Terminal** (Terminal.app 사용 시)
   - ✅ **iTerm** (iTerm2 사용 시)
   - ✅ **Python** (직접 Python 실행 시)

6. 체크박스를 활성화

7. ⚠️ **중요**: Terminal/iTerm을 **완전히 종료**
   - `Cmd+Q`로 완전 종료 (창만 닫으면 안됨)
   
8. Terminal/iTerm 다시 열기

#### 스크린샷 예시 경로
```
시스템 환경설정
└── 보안 및 개인정보 보호
    └── 손쉬운 사용 (좌측 메뉴)
        └── [✓] Terminal
```

---

### 2. 화면 녹화 (Screen Recording) 권한

#### 왜 필요한가요?
- 카카오톡 대화창 화면 캡처
- 화면 변화 감지 (새 메시지 도착 확인)
- 클립보드 접근 (대화 내용 복사)

#### 설정 방법

1. **시스템 환경설정** 열기

2. **보안 및 개인정보 보호** 클릭

3. 왼쪽 사이드바에서 **화면 녹화** 선택

4. 🔒 **자물쇠 아이콘** 클릭

5. 다음 중 하나를 추가:
   - ✅ **Terminal**
   - ✅ **iTerm**
   - ✅ **Python**

6. 체크박스 활성화

7. Terminal 재시작

---

## 🧪 권한 확인 방법

### 테스트 1: 화면 캡처 권한
```bash
cd /Users/ohyeseong/Documents/kakao-repeater
python3 -c "import pyautogui; pyautogui.screenshot().save('test.png'); print('✓ 화면 캡처 성공')"
```

성공하면 `test.png` 파일이 생성됩니다.

### 테스트 2: 키보드 제어 권한
```bash
python3 -c "import pyautogui; pyautogui.press('space'); print('✓ 키보드 제어 성공')"
```

성공하면 스페이스바가 눌러집니다.

### 테스트 3: 클립보드 접근 권한
```bash
python3 -c "import pyperclip; pyperclip.copy('test'); print('클립보드:', pyperclip.paste())"
```

성공하면 "클립보드: test"가 출력됩니다.

---

## ❓ 문제 해결

### 문제 1: 권한을 추가했는데도 작동하지 않음

**해결책:**
1. Terminal/iTerm을 **완전히 종료** (`Cmd+Q`)
2. 시스템 재시작
3. 권한 목록에서 앱을 제거 후 다시 추가

### 문제 2: Terminal이 목록에 없음

**해결책:**
1. `+` 버튼 클릭
2. **응용 프로그램** → **유틸리티** → **Terminal.app** 선택
3. 추가 후 체크박스 활성화

### 문제 3: "This process is not trusted" 오류

**원인:** 손쉬운 사용 권한이 없음

**해결책:**
1. 위의 "손쉬운 사용 권한" 설정 방법 따라하기
2. Terminal 완전 종료 후 재시작
3. 프로그램 다시 실행

### 문제 4: Homebrew Python 사용 시

Homebrew Python (`/opt/homebrew/bin/python3.11`)을 사용하는 경우:

**옵션 A:** Python 실행 파일에 직접 권한 추가
```bash
# Python 실행 파일 경로 확인
which python3.11
# 결과: /opt/homebrew/bin/python3.11

# 시스템 환경설정에서 이 파일을 직접 추가
```

**옵션 B:** Terminal에 권한 추가 (더 쉬움)
- Terminal에 권한을 주면 Terminal에서 실행하는 모든 프로그램이 권한을 상속받음

---

## 🔒 보안 정보

### 권한이 필요한 이유
- **손쉬운 사용**: 다른 앱의 키보드와 마우스를 제어하고 클립보드에 접근하기 위함
- **화면 녹화**: 화면 내용을 읽고 화면 변화를 감지하기 위함

### 안전한가요?
✅ **네, 안전합니다!**
- 모든 코드는 오픈소스로 공개되어 있습니다
- 외부 서버와 통신하지 않습니다
- 로컬에서만 실행됩니다
- 언제든지 권한을 취소할 수 있습니다

### 권한 취소 방법
같은 경로에서 체크박스를 해제하면 됩니다:
- 시스템 환경설정 → 보안 및 개인정보 보호 → 손쉬운 사용/화면 녹화
- Terminal 체크박스 해제

---

## 📱 macOS 버전별 차이

### macOS Ventura (13.x) 이상
- 시스템 설정 → 개인정보 보호 및 보안

### macOS Monterey (12.x) 이하
- 시스템 환경설정 → 보안 및 개인정보 보호

### macOS Big Sur (11.x) 이하
- 시스템 환경설정 → 보안 및 개인정보 보호 → 개인정보 보호

경로는 약간 다르지만 설정 방법은 동일합니다.

---

## ✅ 권한 설정 체크리스트

설정을 완료했는지 확인하세요:

- [ ] 시스템 환경설정 → 보안 및 개인정보 보호 열기
- [ ] 손쉬운 사용 → Terminal 추가 및 활성화
- [ ] 화면 녹화 → Terminal 추가 및 활성화
- [ ] Terminal 완전히 종료 (`Cmd+Q`)
- [ ] Terminal 재시작
- [ ] 프로그램 실행하여 권한 확인
- [ ] 화면 캡처 및 클립보드 테스트 성공 확인

---

## 📞 추가 도움

권한 설정에 문제가 있으면:
1. [TROUBLESHOOTING.md](TROUBLESHOOTING.md) 확인
2. macOS 버전 확인: `sw_vers`
3. Terminal 앱 확인: `echo $TERM_PROGRAM`

---

**마지막 업데이트**: 2026-01-09

