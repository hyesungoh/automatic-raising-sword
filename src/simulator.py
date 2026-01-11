"""
강화 시뮬레이터 엔진

확률 기반으로 강화 결과를 생성하고 전략을 테스트합니다.
"""

import random
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum

from config import (
    LEVEL_PROBABILITIES,
    LEVEL_UPGRADE_COSTS,
    LEVEL_EXPECTED_COSTS,
    LEVEL_SELL_PRICES
)
from strategy import BaseStrategy, StrategyType, create_strategy


class SimResult(Enum):
    """시뮬레이션 강화 결과"""
    SUCCESS = "success"
    MAINTAIN = "maintain"
    DESTROY = "destroy"


@dataclass
class SimulationConfig:
    """시뮬레이션 설정"""
    start_gold: int = 50_000_000
    target_level: int = 18
    min_sell_level: int = 12
    strategy_type: StrategyType = StrategyType.DUAL_THRESHOLD
    lower_threshold: float = 0.2
    upper_threshold: float = 3.0
    profit_threshold: float = 0.5
    # 적응형 전략 옵션
    enable_dynamic_levels: bool = True
    enable_bankruptcy_protection: bool = True
    max_iterations: int = 100_000  # 무한 루프 방지


@dataclass
class SingleRunResult:
    """단일 시뮬레이션 결과"""
    success: bool  # 목표 도달 여부
    is_bankruptcy: bool  # 파산 여부 (골드 부족)
    final_level: int
    total_spent: int  # 총 소모 골드
    total_earned: int  # 판매 수익
    net_cost: int  # 순 비용 (소모 - 수익)
    remaining_gold: int
    upgrade_count: int
    success_count: int
    maintain_count: int
    destroy_count: int
    sell_count: int


@dataclass
class BatchResult:
    """배치 시뮬레이션 결과 (통계)"""
    total_runs: int
    success_count: int
    success_rate: float
    bankruptcy_count: int
    bankruptcy_rate: float
    timeout_count: int  # 최대 반복 도달
    timeout_rate: float
    avg_cost: float
    avg_upgrade_count: float
    avg_sell_count: float
    avg_sell_profit: float
    avg_net_cost: float
    min_cost: int
    max_cost: int


class UpgradeSimulator:
    """강화 시뮬레이터"""
    
    def __init__(self):
        self.probabilities = LEVEL_PROBABILITIES
        self.upgrade_costs = LEVEL_UPGRADE_COSTS
        self.sell_prices = LEVEL_SELL_PRICES
    
    def simulate_upgrade(self, current_level: int) -> SimResult:
        """
        확률 기반 강화 결과 생성
        
        Args:
            current_level: 현재 레벨
            
        Returns:
            SimResult: 강화 결과 (SUCCESS, MAINTAIN, DESTROY)
        """
        if current_level not in self.probabilities:
            return SimResult.MAINTAIN
        
        probs = self.probabilities[current_level]
        rand = random.random()
        
        if rand < probs["success"]:
            return SimResult.SUCCESS
        elif rand < probs["success"] + probs["maintain"]:
            return SimResult.MAINTAIN
        else:
            return SimResult.DESTROY
    
    def run_single(
        self,
        config: SimulationConfig,
        strategy: BaseStrategy
    ) -> SingleRunResult:
        """
        단일 시뮬레이션 실행
        
        Args:
            config: 시뮬레이션 설정
            strategy: 사용할 전략
            
        Returns:
            SingleRunResult: 시뮬레이션 결과
        """
        current_gold = config.start_gold
        current_level = 0
        total_spent = 0  # 전체 소모
        sword_spent = 0  # 현재 검에 소모
        total_earned = 0
        
        upgrade_count = 0
        success_count = 0
        maintain_count = 0
        destroy_count = 0
        sell_count = 0
        
        for _ in range(config.max_iterations):
            # 강화 비용 확인
            upgrade_cost = self.upgrade_costs.get(current_level, 0)
            
            # 골드 부족 체크
            if current_gold < upgrade_cost:
                # 파산
                return SingleRunResult(
                    success=False,
                    is_bankruptcy=True,
                    final_level=current_level,
                    total_spent=total_spent,
                    total_earned=total_earned,
                    net_cost=total_spent - total_earned,
                    remaining_gold=current_gold,
                    upgrade_count=upgrade_count,
                    success_count=success_count,
                    maintain_count=maintain_count,
                    destroy_count=destroy_count,
                    sell_count=sell_count
                )
            
            # 강화 실행
            current_gold -= upgrade_cost
            total_spent += upgrade_cost
            sword_spent += upgrade_cost
            upgrade_count += 1
            
            result = self.simulate_upgrade(current_level)
            
            if result == SimResult.SUCCESS:
                success_count += 1
                current_level += 1
                
                # 목표 도달 체크
                if current_level >= config.target_level:
                    return SingleRunResult(
                        success=True,
                        is_bankruptcy=False,
                        final_level=current_level,
                        total_spent=total_spent,
                        total_earned=total_earned,
                        net_cost=total_spent - total_earned,
                        remaining_gold=current_gold,
                        upgrade_count=upgrade_count,
                        success_count=success_count,
                        maintain_count=maintain_count,
                        destroy_count=destroy_count,
                        sell_count=sell_count
                    )
                
            elif result == SimResult.MAINTAIN:
                maintain_count += 1
                
            elif result == SimResult.DESTROY:
                destroy_count += 1
                current_level = 0
                sword_spent = 0
                continue  # 전략 판단 스킵
            
            # 전략 판단
            decision = strategy.should_sell(
                current_level=current_level,
                spent_gold=sword_spent,
                remaining_gold=current_gold,
                target_level=config.target_level,
                min_sell_level=config.min_sell_level
            )
            
            # 적응형 전략: 파산 위험으로 중지해야 하는 경우
            if "파산 위험" in decision.reason and not decision.should_sell:
                # +0 검이라 판매 불가, 파산 처리
                return SingleRunResult(
                    success=False,
                    is_bankruptcy=True,
                    final_level=current_level,
                    total_spent=total_spent,
                    total_earned=total_earned,
                    net_cost=total_spent - total_earned,
                    remaining_gold=current_gold,
                    upgrade_count=upgrade_count,
                    success_count=success_count,
                    maintain_count=maintain_count,
                    destroy_count=destroy_count,
                    sell_count=sell_count
                )
            
            # 적응형 전략: 동적 목표 도달
            if "목표 레벨" in decision.reason and "도달" in decision.reason:
                return SingleRunResult(
                    success=True,
                    is_bankruptcy=False,
                    final_level=current_level,
                    total_spent=total_spent,
                    total_earned=total_earned,
                    net_cost=total_spent - total_earned,
                    remaining_gold=current_gold,
                    upgrade_count=upgrade_count,
                    success_count=success_count,
                    maintain_count=maintain_count,
                    destroy_count=destroy_count,
                    sell_count=sell_count
                )
            
            if decision.should_sell and current_level > 0:
                # 판매 실행
                sell_price = self.sell_prices.get(current_level, 0)
                current_gold += sell_price
                total_earned += sell_price
                sell_count += 1
                
                # 리셋
                current_level = 0
                sword_spent = 0
        
        # 최대 반복 도달 (타임아웃, 파산 아님)
        return SingleRunResult(
            success=False,
            is_bankruptcy=False,
            final_level=current_level,
            total_spent=total_spent,
            total_earned=total_earned,
            net_cost=total_spent - total_earned,
            remaining_gold=current_gold,
            upgrade_count=upgrade_count,
            success_count=success_count,
            maintain_count=maintain_count,
            destroy_count=destroy_count,
            sell_count=sell_count
        )
    
    def run_batch(
        self,
        config: SimulationConfig,
        count: int,
        progress_callback=None
    ) -> BatchResult:
        """
        배치 시뮬레이션 실행
        
        Args:
            config: 시뮬레이션 설정
            count: 시뮬레이션 횟수
            progress_callback: 진행률 콜백 (0.0 ~ 1.0)
            
        Returns:
            BatchResult: 통계 결과
        """
        # 전략 생성
        strategy = create_strategy(
            config.strategy_type,
            lower_threshold=config.lower_threshold,
            upper_threshold=config.upper_threshold,
            profit_threshold=config.profit_threshold,
            enable_dynamic_levels=config.enable_dynamic_levels,
            enable_bankruptcy_protection=config.enable_bankruptcy_protection
        )
        
        results = []
        
        for i in range(count):
            result = self.run_single(config, strategy)
            results.append(result)
            
            # 진행률 콜백
            if progress_callback and (i + 1) % max(1, count // 100) == 0:
                progress_callback((i + 1) / count)
        
        # 통계 계산
        success_count = sum(1 for r in results if r.success)
        bankruptcy_count = sum(1 for r in results if r.is_bankruptcy)
        timeout_count = sum(1 for r in results if not r.success and not r.is_bankruptcy)
        
        successful_results = [r for r in results if r.success]
        
        if successful_results:
            avg_cost = sum(r.total_spent for r in successful_results) / len(successful_results)
            avg_upgrade = sum(r.upgrade_count for r in successful_results) / len(successful_results)
            avg_sell = sum(r.sell_count for r in successful_results) / len(successful_results)
            avg_profit = sum(r.total_earned for r in successful_results) / len(successful_results)
            avg_net = sum(r.net_cost for r in successful_results) / len(successful_results)
            min_cost = min(r.total_spent for r in successful_results)
            max_cost = max(r.total_spent for r in successful_results)
        else:
            avg_cost = 0
            avg_upgrade = 0
            avg_sell = 0
            avg_profit = 0
            avg_net = 0
            min_cost = 0
            max_cost = 0
        
        return BatchResult(
            total_runs=count,
            success_count=success_count,
            success_rate=success_count / count if count > 0 else 0,
            bankruptcy_count=bankruptcy_count,
            bankruptcy_rate=bankruptcy_count / count if count > 0 else 0,
            timeout_count=timeout_count,
            timeout_rate=timeout_count / count if count > 0 else 0,
            avg_cost=avg_cost,
            avg_upgrade_count=avg_upgrade,
            avg_sell_count=avg_sell,
            avg_sell_profit=avg_profit,
            avg_net_cost=avg_net,
            min_cost=min_cost,
            max_cost=max_cost
        )

