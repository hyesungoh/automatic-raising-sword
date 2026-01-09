# 채팅창 영역 비율 (윈도우 크기 대비)
CHAT_AREA_RATIO = {
    'x_offset': 0.05,    # 좌측 5%
    'y_offset': 0.1,     # 상단 10%
    'width_ratio': 0.9,  # 너비 90%
    'height_ratio': 0.7  # 하단 입력창 제외 70%
}

# 채팅 영역 클릭 위치 (채팅 영역 크기 대비)
CHAT_CLICK_RATIO = {
    'x_ratio': 0.5,      # 채팅 영역 가로 중앙 (50%)
    'y_ratio': 0.42       # 채팅 영역 세로 중앙 (50%)
}

# 입력창 클릭 위치 (윈도우 전체 크기 대비)
INPUT_CLICK_RATIO = {
    'x_ratio': 0.5,      # 윈도우 가로 중앙 (50%)
    'y_ratio': 0.92      # 윈도우 세로 하단 근처 (92% 지점)
}

# 화면 변화 감지 설정
SCREEN_CHANGE_THRESHOLD = 2000  # 픽셀 차이 임계값 (높을수록 큰 변화만 감지)
SCREEN_CHECK_INTERVAL = 0.3     # 화면 체크 간격 (초)

# 최대 대기 시간 설정
MAX_WAIT_TIMEOUT = 30  # 초 단위 (화면 변화 없을 시 재시도)

# 키 입력 간 딜레이 (초)
KEY_DELAY = 0.1

# 클립보드 복사 딜레이 (초)
CLIPBOARD_DELAY = 0.2

