"""
전략 시뮬레이터 GUI

확률 기반 시뮬레이션으로 전략 효과를 빠르게 검증합니다.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading

from simulator import UpgradeSimulator, SimulationConfig, BatchResult
from strategy import StrategyType


class SimulatorGUI:
    """시뮬레이터 GUI 클래스"""
    
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("전략 시뮬레이터")
        self.window.geometry("550x750")
        self.window.resizable(False, False)
        self.window.configure(bg='white')
        
        self.simulator = UpgradeSimulator()
        self.is_running = False
        
        # 변수
        self.strategy_var = tk.StringVar(value="dual_threshold")
        
        self.create_widgets()
    
    def create_widgets(self):
        """GUI 위젯 생성"""
        main_frame = tk.Frame(self.window, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 제목
        title_label = tk.Label(
            main_frame,
            text="전략 시뮬레이터",
            bg='white',
            fg='black',
            font=('AppleGothic', 20, 'bold')
        )
        title_label.pack(pady=(0, 5))
        
        desc_label = tk.Label(
            main_frame,
            text="확률 기반 시뮬레이션으로 전략 효과를 빠르게 검증합니다",
            bg='white',
            fg='#666',
            font=('AppleGothic', 10)
        )
        desc_label.pack(pady=(0, 15))
        
        # === 설정 섹션 ===
        settings_frame = tk.LabelFrame(
            main_frame,
            text="시뮬레이션 설정",
            bg='white',
            fg='black',
            font=('AppleGothic', 11, 'bold'),
            relief=tk.GROOVE,
            bd=2
        )
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        settings_inner = tk.Frame(settings_frame, bg='white')
        settings_inner.pack(fill=tk.X, padx=10, pady=10)
        
        # 시작 골드
        gold_row = tk.Frame(settings_inner, bg='white')
        gold_row.pack(fill=tk.X, pady=3)
        
        tk.Label(
            gold_row,
            text="시작 골드:",
            bg='white',
            font=('AppleGothic', 11),
            width=12,
            anchor='w'
        ).pack(side=tk.LEFT)
        
        self.start_gold_entry = tk.Entry(
            gold_row,
            font=('AppleGothic', 11),
            width=15,
            relief=tk.SOLID,
            bd=1
        )
        self.start_gold_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.start_gold_entry.insert(0, "50000000")
        
        tk.Label(
            gold_row,
            text="G",
            bg='white',
            font=('AppleGothic', 11)
        ).pack(side=tk.LEFT)
        
        # 목표 레벨 / 판매 최소 레벨
        level_row = tk.Frame(settings_inner, bg='white')
        level_row.pack(fill=tk.X, pady=3)
        
        tk.Label(
            level_row,
            text="목표 레벨:",
            bg='white',
            font=('AppleGothic', 11),
            width=12,
            anchor='w'
        ).pack(side=tk.LEFT)
        
        self.target_level_entry = tk.Entry(
            level_row,
            font=('AppleGothic', 11),
            width=5,
            relief=tk.SOLID,
            bd=1
        )
        self.target_level_entry.pack(side=tk.LEFT, padx=(0, 15))
        self.target_level_entry.insert(0, "18")
        
        tk.Label(
            level_row,
            text="판매 최소:",
            bg='white',
            font=('AppleGothic', 11)
        ).pack(side=tk.LEFT)
        
        self.min_sell_entry = tk.Entry(
            level_row,
            font=('AppleGothic', 11),
            width=5,
            relief=tk.SOLID,
            bd=1
        )
        self.min_sell_entry.pack(side=tk.LEFT)
        self.min_sell_entry.insert(0, "12")
        
        # 시뮬레이션 횟수
        count_row = tk.Frame(settings_inner, bg='white')
        count_row.pack(fill=tk.X, pady=3)
        
        tk.Label(
            count_row,
            text="시뮬레이션 횟수:",
            bg='white',
            font=('AppleGothic', 11),
            width=12,
            anchor='w'
        ).pack(side=tk.LEFT)
        
        self.count_var = tk.StringVar(value="1000")
        count_combo = ttk.Combobox(
            count_row,
            textvariable=self.count_var,
            values=["100", "1000", "5000", "10000", "50000"],
            font=('AppleGothic', 11),
            width=10,
            state="readonly"
        )
        count_combo.pack(side=tk.LEFT)
        
        # === 전략 선택 ===
        strategy_frame = tk.LabelFrame(
            main_frame,
            text="전략 선택",
            bg='white',
            fg='black',
            font=('AppleGothic', 11, 'bold'),
            relief=tk.GROOVE,
            bd=2
        )
        strategy_frame.pack(fill=tk.X, pady=(0, 10))
        
        strategy_inner = tk.Frame(strategy_frame, bg='white')
        strategy_inner.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Radiobutton(
            strategy_inner,
            text="이중 임계값 (운 좋으면 판매, 손해면 본전 각오)",
            variable=self.strategy_var,
            value="dual_threshold",
            bg='white',
            font=('AppleGothic', 10),
            command=self.toggle_strategy_params
        ).pack(anchor=tk.W)
        
        tk.Radiobutton(
            strategy_inner,
            text="목표 지향 (목표까지 재화 고려한 동적 결정)",
            variable=self.strategy_var,
            value="target_oriented",
            bg='white',
            font=('AppleGothic', 10),
            command=self.toggle_strategy_params
        ).pack(anchor=tk.W)
        
        tk.Radiobutton(
            strategy_inner,
            text="적응형 (파산 방지 + 동적 레벨 조정)",
            variable=self.strategy_var,
            value="adaptive",
            bg='white',
            font=('AppleGothic', 10),
            command=self.toggle_strategy_params
        ).pack(anchor=tk.W)
        
        # 이중 임계값 파라미터
        self.dual_params = tk.Frame(strategy_inner, bg='white')
        self.dual_params.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(
            self.dual_params,
            text="하한:",
            bg='white',
            font=('AppleGothic', 10)
        ).pack(side=tk.LEFT)
        
        self.lower_entry = tk.Entry(
            self.dual_params,
            font=('AppleGothic', 10),
            width=5,
            relief=tk.SOLID,
            bd=1
        )
        self.lower_entry.pack(side=tk.LEFT, padx=(2, 10))
        self.lower_entry.insert(0, "0.2")
        
        tk.Label(
            self.dual_params,
            text="상한:",
            bg='white',
            font=('AppleGothic', 10)
        ).pack(side=tk.LEFT)
        
        self.upper_entry = tk.Entry(
            self.dual_params,
            font=('AppleGothic', 10),
            width=5,
            relief=tk.SOLID,
            bd=1
        )
        self.upper_entry.pack(side=tk.LEFT, padx=2)
        self.upper_entry.insert(0, "3.0")
        
        # 목표 지향 파라미터
        self.target_params = tk.Frame(strategy_inner, bg='white')
        
        tk.Label(
            self.target_params,
            text="이익 임계값:",
            bg='white',
            font=('AppleGothic', 10)
        ).pack(side=tk.LEFT)
        
        self.profit_entry = tk.Entry(
            self.target_params,
            font=('AppleGothic', 10),
            width=5,
            relief=tk.SOLID,
            bd=1
        )
        self.profit_entry.pack(side=tk.LEFT, padx=2)
        self.profit_entry.insert(0, "0.5")
        
        # 적응형 전략 파라미터
        self.adaptive_params = tk.Frame(strategy_inner, bg='white')
        
        adaptive_row1 = tk.Frame(self.adaptive_params, bg='white')
        adaptive_row1.pack(fill=tk.X, pady=2)
        
        tk.Label(
            adaptive_row1,
            text="하한:",
            bg='white',
            font=('AppleGothic', 10)
        ).pack(side=tk.LEFT)
        
        self.adaptive_lower_entry = tk.Entry(
            adaptive_row1,
            font=('AppleGothic', 10),
            width=5,
            relief=tk.SOLID,
            bd=1
        )
        self.adaptive_lower_entry.pack(side=tk.LEFT, padx=(2, 10))
        self.adaptive_lower_entry.insert(0, "0.2")
        
        tk.Label(
            adaptive_row1,
            text="상한:",
            bg='white',
            font=('AppleGothic', 10)
        ).pack(side=tk.LEFT)
        
        self.adaptive_upper_entry = tk.Entry(
            adaptive_row1,
            font=('AppleGothic', 10),
            width=5,
            relief=tk.SOLID,
            bd=1
        )
        self.adaptive_upper_entry.pack(side=tk.LEFT, padx=2)
        self.adaptive_upper_entry.insert(0, "3.0")
        
        adaptive_row2 = tk.Frame(self.adaptive_params, bg='white')
        adaptive_row2.pack(fill=tk.X, pady=2)
        
        self.enable_dynamic_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            adaptive_row2,
            text="동적 레벨",
            variable=self.enable_dynamic_var,
            bg='white',
            font=('AppleGothic', 10)
        ).pack(side=tk.LEFT)
        
        self.enable_bankruptcy_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            adaptive_row2,
            text="파산 방지",
            variable=self.enable_bankruptcy_var,
            bg='white',
            font=('AppleGothic', 10)
        ).pack(side=tk.LEFT, padx=10)
        
        # === 버튼 ===
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(pady=10)
        
        self.start_button = tk.Button(
            button_frame,
            text="▶ 시뮬레이션 시작",
            command=self.start_simulation,
            width=18,
            height=2,
            font=('AppleGothic', 12, 'bold'),
            bg='#2196F3',
            fg='white',
            activebackground='#1976D2',
            activeforeground='white',
            relief=tk.RAISED,
            bd=3,
            cursor='hand2'
        )
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.reset_button = tk.Button(
            button_frame,
            text="초기화",
            command=self.reset_results,
            width=10,
            height=2,
            font=('AppleGothic', 12),
            bg='#9E9E9E',
            fg='white',
            activebackground='#757575',
            activeforeground='white',
            relief=tk.RAISED,
            bd=3,
            cursor='hand2'
        )
        self.reset_button.pack(side=tk.LEFT, padx=5)
        
        # === 진행률 ===
        progress_frame = tk.Frame(main_frame, bg='white')
        progress_frame.pack(fill=tk.X, pady=5)
        
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            maximum=100,
            length=500
        )
        self.progress_bar.pack(fill=tk.X)
        
        self.progress_label = tk.Label(
            progress_frame,
            text="대기 중...",
            bg='white',
            fg='#666',
            font=('AppleGothic', 10)
        )
        self.progress_label.pack()
        
        # === 결과 섹션 ===
        result_frame = tk.LabelFrame(
            main_frame,
            text="📊 시뮬레이션 결과",
            bg='white',
            fg='black',
            font=('AppleGothic', 11, 'bold'),
            relief=tk.GROOVE,
            bd=2
        )
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        result_inner = tk.Frame(result_frame, bg='white')
        result_inner.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        self.result_text = tk.Text(
            result_inner,
            font=('AppleGothic', 11),
            bg='#f5f5f5',
            fg='black',
            relief=tk.FLAT,
            height=12,
            state=tk.DISABLED
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
        # 초기 상태
        self.toggle_strategy_params()
    
    def toggle_strategy_params(self):
        """전략 파라미터 토글"""
        strategy = self.strategy_var.get()
        
        # 모든 파라미터 프레임 숨기기
        self.dual_params.pack_forget()
        self.target_params.pack_forget()
        self.adaptive_params.pack_forget()
        
        if strategy == "dual_threshold":
            self.dual_params.pack(fill=tk.X, padx=20, pady=5)
        elif strategy == "target_oriented":
            self.target_params.pack(fill=tk.X, padx=20, pady=5)
        elif strategy == "adaptive":
            self.adaptive_params.pack(fill=tk.X, padx=20, pady=5)
    
    def start_simulation(self):
        """시뮬레이션 시작"""
        if self.is_running:
            return
        
        # 입력 파싱
        try:
            start_gold = int(self.start_gold_entry.get().replace(',', ''))
            target_level = int(self.target_level_entry.get())
            min_sell = int(self.min_sell_entry.get())
            count = int(self.count_var.get())
            
            strategy_str = self.strategy_var.get()
            
            if strategy_str == "dual_threshold":
                strategy_type = StrategyType.DUAL_THRESHOLD
                lower = float(self.lower_entry.get())
                upper = float(self.upper_entry.get())
                profit = 0.3
                enable_dynamic = True
                enable_bankruptcy = True
            elif strategy_str == "target_oriented":
                strategy_type = StrategyType.TARGET_ORIENTED
                lower = 0.7
                upper = 1.3
                profit = float(self.profit_entry.get())
                enable_dynamic = True
                enable_bankruptcy = True
            else:  # adaptive
                strategy_type = StrategyType.ADAPTIVE
                lower = float(self.adaptive_lower_entry.get())
                upper = float(self.adaptive_upper_entry.get())
                profit = 0.5
                enable_dynamic = self.enable_dynamic_var.get()
                enable_bankruptcy = self.enable_bankruptcy_var.get()
                
        except ValueError as e:
            messagebox.showerror("오류", f"입력값 오류: {e}")
            return
        
        config = SimulationConfig(
            start_gold=start_gold,
            target_level=target_level,
            min_sell_level=min_sell,
            strategy_type=strategy_type,
            lower_threshold=lower,
            upper_threshold=upper,
            profit_threshold=profit,
            enable_dynamic_levels=enable_dynamic,
            enable_bankruptcy_protection=enable_bankruptcy
        )
        
        # UI 상태 변경
        self.is_running = True
        self.start_button.config(state=tk.DISABLED)
        self.progress_var.set(0)
        self.progress_label.config(text="시뮬레이션 진행 중...")
        
        # 별도 스레드에서 실행
        thread = threading.Thread(
            target=self.run_simulation,
            args=(config, count),
            daemon=True
        )
        thread.start()
    
    def run_simulation(self, config: SimulationConfig, count: int):
        """시뮬레이션 실행 (별도 스레드)"""
        def update_progress(progress: float):
            self.window.after(0, lambda: self.progress_var.set(progress * 100))
            self.window.after(0, lambda: self.progress_label.config(
                text=f"진행 중... {progress * 100:.1f}%"
            ))
        
        try:
            result = self.simulator.run_batch(config, count, update_progress)
            self.window.after(0, lambda: self.show_result(config, result))
        except Exception as e:
            self.window.after(0, lambda: messagebox.showerror("오류", str(e)))
        finally:
            self.window.after(0, self.reset_ui)
    
    def show_result(self, config: SimulationConfig, result: BatchResult):
        """결과 표시"""
        if config.strategy_type == StrategyType.DUAL_THRESHOLD:
            strategy_name = "이중 임계값"
            param_str = f"하한: {config.lower_threshold}, 상한: {config.upper_threshold}"
        elif config.strategy_type == StrategyType.TARGET_ORIENTED:
            strategy_name = "목표 지향"
            param_str = f"이익 임계값: {config.profit_threshold}"
        else:  # ADAPTIVE
            strategy_name = "적응형"
            features = []
            if config.enable_dynamic_levels:
                features.append("동적레벨")
            if config.enable_bankruptcy_protection:
                features.append("파산방지")
            param_str = f"하한: {config.lower_threshold}, 상한: {config.upper_threshold}, 기능: {'+'.join(features) if features else '없음'}"
        
        text = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🎯 목표: +{config.target_level} | 전략: {strategy_name}
  📌 {param_str}
  💰 시작 골드: {config.start_gold:,}G
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ✅ 성공률: {result.success_rate * 100:.1f}% ({result.success_count:,} / {result.total_runs:,})
  ⚠️ 파산율: {result.bankruptcy_rate * 100:.1f}% ({result.bankruptcy_count:,})
  ⏱️ 타임아웃: {result.timeout_rate * 100:.1f}% ({result.timeout_count:,})

  💸 평균 소모 비용: {result.avg_cost:,.0f}G
  📈 평균 강화 횟수: {result.avg_upgrade_count:,.0f}회
  💶 평균 판매: {result.avg_sell_count:.1f}회 (+{result.avg_sell_profit:,.0f}G)
  📊 평균 순비용: {result.avg_net_cost:,.0f}G

  🔻 최소 비용: {result.min_cost:,}G
  🔺 최대 비용: {result.max_cost:,}G

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete('1.0', tk.END)
        self.result_text.insert('1.0', text)
        self.result_text.config(state=tk.DISABLED)
        
        self.progress_label.config(text=f"완료! ({result.total_runs:,}회 시뮬레이션)")
    
    def reset_results(self):
        """결과 초기화"""
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete('1.0', tk.END)
        self.result_text.config(state=tk.DISABLED)
        self.progress_var.set(0)
        self.progress_label.config(text="대기 중...")
    
    def reset_ui(self):
        """UI 상태 초기화"""
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
    
    def run(self):
        """GUI 실행"""
        self.window.mainloop()

