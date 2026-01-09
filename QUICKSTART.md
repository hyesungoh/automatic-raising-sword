# 빠른 시작 가이드

## 1분 안에 시작하기

### 1️⃣ Python 패키지 설치

```bash
cd /Users/ohyeseong/Documents/kakao-repeater
pip install -r requirements.txt
```

### 2️⃣ macOS 권한 설정 ⚠️ 필수!

**시스템 환경설정** → **보안 및 개인정보 보호**

- ✅ **손쉬운 사용**: Terminal 추가 (키보드 제어 및 클릭)
- ✅ **화면 녹화**: Terminal 추가 (화면 캡처 및 클립보드 접근)

권한 설정 후 **Terminal 완전 종료** (`Cmd+Q`) 후 재시작!

📖 상세 가이드: [PERMISSIONS.md](PERMISSIONS.md)

### 3️⃣ 실행

```bash
python src/main.py
```

### 4️⃣ 사용

1. 카카오톡 대화창 열기
2. GUI에서 설정
   - 찾을 텍스트: `완료` (예시)
   - 최소 골드: `0` (비활성화) 또는 `100000` (10만G)
   - 응답 대기 시간: `3`초
3. **시작** 버튼 클릭

---

## 테스트 실행

환경이 제대로 설정되었는지 확인:

```bash
python test_setup.py
```

---

## 문제가 있나요?

전체 가이드를 확인하세요:
- [설치 가이드](setup_guide.md)
- [사용 방법](USAGE.md)
- [README](README.md)

