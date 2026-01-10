"""
강화 전략 모듈

전략 2: 이중 임계값 전략
전략 3: 목표 지향 동적 전략
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from config import LEVEL_EXPECTED_COSTS, LEVEL_SELL_PRICES


class StrategyType(Enum):
    """전략 타입"""
    DUAL_THRESHOLD = "dual_threshold"  # 전략 2
    TARGET_ORIENTED = "target_oriented"  # 전략 3


@dataclass
class StrategyDecision:
    """전략 결정 결과"""
    should_sell: bool
    reason: str
    profit: int  # 예상 순이익 (판매 시)
    progress_ratio: float  # 기대 비용 대비 진행률


class BaseStrategy(ABC):
    """전략 기본 클래스"""
    
    @abstractmethod
    def should_sell(
        self,
        current_level: int,
        spent_gold: int,
        remaining_gold: int,
        target_level: int,
        min_sell_level: int
    ) -> StrategyDecision:
        """
        판매 여부 결정
        
        Args:
            current_level: 현재 강화 레벨
            spent_gold: 현재 검에 소모한 총 골드
            remaining_gold: 남은 골드
            target_level: 목표 레벨
            min_sell_level: 판매 가능 최소 레벨
            
        Returns:
            StrategyDecision: 판매 결정 및 이유
        """
        pass
    
    def get_expected_cost(self, level: int) -> int:
        """해당 레벨까지의 기대 비용"""
        return LEVEL_EXPECTED_COSTS.get(level, 0)
    
    def get_sell_price(self, level: int) -> int:
        """해당 레벨 검의 판매 가격"""
        return LEVEL_SELL_PRICES.get(level, 0)
    
    def get_cost_to_target(self, current_level: int, target_level: int) -> int:
        """현재 레벨에서 목표 레벨까지 기대 비용"""
        current_cost = self.get_expected_cost(current_level)
        target_cost = self.get_expected_cost(target_level)
        return max(0, target_cost - current_cost)


class DualThresholdStrategy(BaseStrategy):
    """
    전략 2: 이중 임계값 전략
    
    - 소모 비용이 기대 비용의 lower_threshold 미만: 무조건 판매 (대박)
    - 소모 비용이 기대 비용의 upper_threshold 초과: 무조건 계속 (본전 각오)
    - 그 사이: 남은 골드가 다음 단계 기대 비용보다 적으면 판매
    """
    
    def __init__(self, lower_threshold: float = 0.2, upper_threshold: float = 3.0):
        """
        Args:
            lower_threshold: 하한 비율 (기본 0.2 = 20%, 시뮬레이션 최적값)
            upper_threshold: 상한 비율 (기본 3.0 = 300%, 손해 시 계속 강화)
        """
        self.lower_threshold = lower_threshold
        self.upper_threshold = upper_threshold
    
    def should_sell(
        self,
        current_level: int,
        spent_gold: int,
        remaining_gold: int,
        target_level: int,
        min_sell_level: int
    ) -> StrategyDecision:
        # 판매 가능 레벨 미만이면 무조건 계속
        if current_level < min_sell_level:
            return StrategyDecision(
                should_sell=False,
                reason=f"판매 가능 레벨({min_sell_level}) 미만",
                profit=0,
                progress_ratio=0.0
            )
        
        # 목표 레벨 도달 시 종료 (판매하지 않음)
        if current_level >= target_level:
            return StrategyDecision(
                should_sell=False,
                reason=f"목표 레벨({target_level}) 도달!",
                profit=0,
                progress_ratio=1.0
            )
        
        expected_cost = self.get_expected_cost(current_level)
        sell_price = self.get_sell_price(current_level)
        profit = sell_price - spent_gold
        progress_ratio = spent_gold / expected_cost if expected_cost > 0 else 0.0
        
        lower_limit = expected_cost * self.lower_threshold
        upper_limit = expected_cost * self.upper_threshold
        
        # 케이스 1: 확실한 이익 (대박)
        if spent_gold < lower_limit:
            return StrategyDecision(
                should_sell=True,
                reason=f"대박! 소모({spent_gold:,}G) < 하한({lower_limit:,.0f}G)",
                profit=profit,
                progress_ratio=progress_ratio
            )
        
        # 케이스 2: 확실한 손해 (본전 각오)
        if spent_gold > upper_limit:
            return StrategyDecision(
                should_sell=False,
                reason=f"본전 각오. 소모({spent_gold:,}G) > 상한({upper_limit:,.0f}G)",
                profit=profit,
                progress_ratio=progress_ratio
            )
        
        # 케이스 3: 중간 - 남은 골드 고려
        cost_to_next = self.get_cost_to_target(current_level, current_level + 1)
        
        if remaining_gold < cost_to_next:
            return StrategyDecision(
                should_sell=True,
                reason=f"재화 부족. 남은({remaining_gold:,}G) < 다음 기대({cost_to_next:,}G)",
                profit=profit,
                progress_ratio=progress_ratio
            )
        
        return StrategyDecision(
            should_sell=False,
            reason=f"중간 구간. 재화 충분 → 계속 강화",
            profit=profit,
            progress_ratio=progress_ratio
        )


class TargetOrientedStrategy(BaseStrategy):
    """
    전략 3: 목표 지향 동적 전략
    
    - 목표 레벨까지의 기대 비용을 고려
    - 큰 이익 확정 시 판매
    - 재화 부족 시 판매하여 재기
    """
    
    def __init__(self, profit_threshold: float = 0.5):
        """
        Args:
            profit_threshold: 이익 임계값 비율 (기본 0.5 = 50%)
                             기대 비용의 (1 - threshold) 미만 소모 시 판매
        """
        self.profit_threshold = profit_threshold
    
    def should_sell(
        self,
        current_level: int,
        spent_gold: int,
        remaining_gold: int,
        target_level: int,
        min_sell_level: int
    ) -> StrategyDecision:
        # 판매 가능 레벨 미만이면 무조건 계속
        if current_level < min_sell_level:
            return StrategyDecision(
                should_sell=False,
                reason=f"판매 가능 레벨({min_sell_level}) 미만",
                profit=0,
                progress_ratio=0.0
            )
        
        # 목표 레벨 도달 시 종료 (판매하지 않음)
        if current_level >= target_level:
            return StrategyDecision(
                should_sell=False,
                reason=f"목표 레벨({target_level}) 도달!",
                profit=0,
                progress_ratio=1.0
            )
        
        expected_cost = self.get_expected_cost(current_level)
        sell_price = self.get_sell_price(current_level)
        profit = sell_price - spent_gold
        cost_to_target = self.get_cost_to_target(current_level, target_level)
        progress_ratio = spent_gold / expected_cost if expected_cost > 0 else 0.0
        
        profit_limit = expected_cost * (1 - self.profit_threshold)
        
        # 케이스 1: 큰 이익 확정
        if spent_gold < profit_limit:
            return StrategyDecision(
                should_sell=True,
                reason=f"큰 이익! 소모({spent_gold:,}G) < 이익 기준({profit_limit:,.0f}G)",
                profit=profit,
                progress_ratio=progress_ratio
            )
        
        # 케이스 2: 재화 부족 + 이익 가능
        if remaining_gold < cost_to_target and profit > 0:
            return StrategyDecision(
                should_sell=True,
                reason=f"재화 부족 & 이익 가능. 남은({remaining_gold:,}G) < 목표까지({cost_to_target:,}G)",
                profit=profit,
                progress_ratio=progress_ratio
            )
        
        # 케이스 3: 계속 강화
        if profit > 0:
            reason = f"이익 가능({profit:,}G)하나 재화 충분 → 목표 도전"
        else:
            reason = f"손실 상태({profit:,}G) → 본전 각오로 계속"
        
        return StrategyDecision(
            should_sell=False,
            reason=reason,
            profit=profit,
            progress_ratio=progress_ratio
        )


def create_strategy(
    strategy_type: StrategyType,
    lower_threshold: float = 0.2,
    upper_threshold: float = 3.0,
    profit_threshold: float = 0.5
) -> BaseStrategy:
    """
    전략 객체 생성 팩토리 함수
    
    Args:
        strategy_type: 전략 타입
        lower_threshold: 전략 2 하한 비율
        upper_threshold: 전략 2 상한 비율
        profit_threshold: 전략 3 이익 임계값 비율
        
    Returns:
        BaseStrategy: 전략 객체
    """
    if strategy_type == StrategyType.DUAL_THRESHOLD:
        return DualThresholdStrategy(lower_threshold, upper_threshold)
    elif strategy_type == StrategyType.TARGET_ORIENTED:
        return TargetOrientedStrategy(profit_threshold)
    else:
        raise ValueError(f"Unknown strategy type: {strategy_type}")

