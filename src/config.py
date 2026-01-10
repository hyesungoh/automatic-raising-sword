# 레벨별 누적 기대 비용 (골드)
# +0부터 해당 레벨까지 도달하는데 필요한 평균 비용
# 계산 공식: E[N→N+1] = (강화비용 + 파괴율 × E[0→N]) / 성공률
LEVEL_EXPECTED_COSTS = {
    0: 0,
    1: 10,
    2: 32,
    3: 95,
    4: 239,
    5: 596,
    6: 1_728,
    7: 4_298,
    8: 10_368,
    9: 27_282,
    10: 69_822,
    11: 176_313,
    12: 384_003,
    13: 729_189,
    14: 1_348_325,
    15: 2_601_433,
    16: 5_191_832,
    17: 12_618_739,
    18: 29_927_611,
    19: 115_984_574,
    20: 713_362_507,
}

# 레벨별 1회 강화 비용 (골드)
LEVEL_UPGRADE_COSTS = {
    0: 10,
    1: 20,
    2: 50,
    3: 100,
    4: 200,
    5: 500,
    6: 1_000,
    7: 2_000,
    8: 5_000,
    9: 10_000,
    10: 20_000,
    11: 30_000,
    12: 40_000,
    13: 50_000,
    14: 70_000,
    15: 100_000,
    16: 150_000,
    17: 200_000,
    18: 300_000,
    19: 500_000,
}

# 판매 가격 (기대 비용과 유사하다고 가정)
LEVEL_SELL_PRICES = LEVEL_EXPECTED_COSTS.copy()

# 판매 가능 최소 레벨
MIN_SELL_LEVEL = 12

# 레벨별 성공/유지/파괴 확률 (소수점)
# 시뮬레이터에서 사용
LEVEL_PROBABILITIES = {
    0: {"success": 1.000, "maintain": 0.000, "destroy": 0.000},
    1: {"success": 0.898, "maintain": 0.102, "destroy": 0.000},
    2: {"success": 0.803, "maintain": 0.197, "destroy": 0.000},
    3: {"success": 0.702, "maintain": 0.280, "destroy": 0.018},
    4: {"success": 0.596, "maintain": 0.350, "destroy": 0.053},
    5: {"success": 0.498, "maintain": 0.397, "destroy": 0.106},
    6: {"success": 0.455, "maintain": 0.447, "destroy": 0.098},
    7: {"success": 0.401, "maintain": 0.498, "destroy": 0.101},
    8: {"success": 0.358, "maintain": 0.539, "destroy": 0.102},
    9: {"success": 0.296, "maintain": 0.609, "destroy": 0.095},
    10: {"success": 0.256, "maintain": 0.640, "destroy": 0.104},
    11: {"success": 0.220, "maintain": 0.691, "destroy": 0.089},
    12: {"success": 0.216, "maintain": 0.695, "destroy": 0.090},
    13: {"success": 0.195, "maintain": 0.708, "destroy": 0.097},
    14: {"success": 0.158, "maintain": 0.747, "destroy": 0.095},
    15: {"success": 0.141, "maintain": 0.757, "destroy": 0.102},
    16: {"success": 0.102, "maintain": 0.781, "destroy": 0.117},
    17: {"success": 0.083, "maintain": 0.820, "destroy": 0.098},
    18: {"success": 0.048, "maintain": 0.824, "destroy": 0.128},
    19: {"success": 0.022, "maintain": 0.870, "destroy": 0.109},
}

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
    'y_ratio': 0.46       # 채팅 영역 세로 중앙 (50%)
}

# 입력창 클릭 위치 (윈도우 전체 크기 대비)
INPUT_CLICK_RATIO = {
    'x_ratio': 0.5,      # 윈도우 가로 중앙 (50%)
    'y_ratio': 0.92      # 윈도우 세로 하단 근처 (92% 지점)
}

# 화면 변화 감지 설정
SCREEN_CHANGE_THRESHOLD = 500000  # 픽셀 차이 임계값 (높을수록 큰 변화만 감지) (확실한 채팅 변화만 감지하는 50만)
SCREEN_CHECK_INTERVAL = 0.3     # 화면 체크 간격 (초)

# 최대 대기 시간 설정
MAX_WAIT_TIMEOUT = 30  # 초 단위 (화면 변화 없을 시 재시도)

# 키 입력 간 딜레이 (초)
KEY_DELAY = 0.1

# 클립보드 복사 딜레이 (초)
CLIPBOARD_DELAY = 0.2

