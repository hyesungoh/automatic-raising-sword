import tkinter as tk
from tkinter import ttk, messagebox
import threading
from automation import KakaoAutomation, StrategyAutomation
from strategy import StrategyType, create_strategy


class AutomationGUI:
    """카카오톡 자동화 GUI 클래스"""
    
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("자동 검키우기")
        self.window.geometry("550x1000")
        self.window.resizable(False, False)
        
        # 흰색 배경 강제
        self.window.configure(bg='white')
        
        self.automation = None
        self.thread = None
        
        # 모드 변수
        self.mode_var = tk.StringVar(value="simple")  # simple or strategy
        self.strategy_var = tk.StringVar(value="dual_threshold")
        
        self.create_widgets()
        
    def create_widgets(self):
        """GUI 위젯 생성"""
        # 메인 프레임
        main_frame = tk.Frame(self.window, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 제목
        title_label = tk.Label(
            main_frame,
            text="자동 검키우기",
            bg='white',
            fg='black',
            font=('AppleGothic', 20, 'bold')
        )
        title_label.pack(pady=(0, 15))
        
        # === 모드 선택 섹션 ===
        mode_frame = tk.LabelFrame(
            main_frame,
            text="모드 선택",
            bg='white',
            fg='black',
            font=('AppleGothic', 11, 'bold'),
            relief=tk.GROOVE,
            bd=2
        )
        mode_frame.pack(fill=tk.X, pady=(0, 15))
        
        mode_inner = tk.Frame(mode_frame, bg='white')
        mode_inner.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Radiobutton(
            mode_inner,
            text="단순 모드 (텍스트/골드 조건)",
            variable=self.mode_var,
            value="simple",
            bg='white',
            font=('AppleGothic', 11),
            command=self.toggle_mode
        ).pack(anchor=tk.W)
        
        tk.Radiobutton(
            mode_inner,
            text="전략 모드 (자동 판매 전략)",
            variable=self.mode_var,
            value="strategy",
            bg='white',
            font=('AppleGothic', 11),
            command=self.toggle_mode
        ).pack(anchor=tk.W)
        
        # === 단순 모드 프레임 ===
        self.simple_frame = tk.Frame(main_frame, bg='white')
        self.simple_frame.pack(fill=tk.X)
        
        # 찾을 텍스트
        text_section = tk.Frame(self.simple_frame, bg='white')
        text_section.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            text_section,
            text="찾을 텍스트:",
            bg='white',
            fg='black',
            font=('AppleGothic', 12),
            width=12,
            anchor='w'
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.target_text_entry = tk.Entry(
            text_section,
            font=('AppleGothic', 12),
            bg='white',
            fg='black',
            insertbackground='black',
            relief=tk.SOLID,
            bd=2
        )
        self.target_text_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # === 전략 모드 프레임 ===
        self.strategy_frame = tk.Frame(main_frame, bg='white')
        
        # 전략 선택
        strategy_select = tk.Frame(self.strategy_frame, bg='white')
        strategy_select.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            strategy_select,
            text="전략 선택",
            bg='white',
            fg='#333',
            font=('AppleGothic', 11, 'bold')
        ).pack(anchor=tk.W)
        
        tk.Radiobutton(
            strategy_select,
            text="이중 임계값 (운 좋으면 판매, 손해면 본전 각오)",
            variable=self.strategy_var,
            value="dual_threshold",
            bg='white',
            font=('AppleGothic', 10),
            command=self.toggle_strategy_params
        ).pack(anchor=tk.W, padx=10)
        
        tk.Radiobutton(
            strategy_select,
            text="목표 지향 (목표까지 재화 고려한 동적 결정)",
            variable=self.strategy_var,
            value="target_oriented",
            bg='white',
            font=('AppleGothic', 10),
            command=self.toggle_strategy_params
        ).pack(anchor=tk.W, padx=10)
        
        tk.Radiobutton(
            strategy_select,
            text="적응형 (파산 방지 + 동적 레벨 조정)",
            variable=self.strategy_var,
            value="adaptive",
            bg='white',
            font=('AppleGothic', 10),
            command=self.toggle_strategy_params
        ).pack(anchor=tk.W, padx=10)
        
        # 목표 레벨
        target_section = tk.Frame(self.strategy_frame, bg='white')
        target_section.pack(fill=tk.X, pady=(10, 5))
        
        tk.Label(
            target_section,
            text="목표 레벨:",
            bg='white',
            fg='black',
            font=('AppleGothic', 12),
            width=12,
            anchor='w'
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.target_level_entry = tk.Entry(
            target_section,
            font=('AppleGothic', 12),
            bg='white',
            fg='black',
            width=8,
            relief=tk.SOLID,
            bd=2
        )
        self.target_level_entry.pack(side=tk.LEFT)
        self.target_level_entry.insert(0, "18")
        
        tk.Label(
            target_section,
            text="(예: 18 = +18)",
            bg='white',
            fg='#666',
            font=('AppleGothic', 10)
        ).pack(side=tk.LEFT, padx=5)
        
        # 판매 가능 최소 레벨
        min_sell_section = tk.Frame(self.strategy_frame, bg='white')
        min_sell_section.pack(fill=tk.X, pady=5)
        
        tk.Label(
            min_sell_section,
            text="판매 최소 레벨:",
            bg='white',
            fg='black',
            font=('AppleGothic', 12),
            width=12,
            anchor='w'
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.min_sell_level_entry = tk.Entry(
            min_sell_section,
            font=('AppleGothic', 12),
            bg='white',
            fg='black',
            width=8,
            relief=tk.SOLID,
            bd=2
        )
        self.min_sell_level_entry.pack(side=tk.LEFT)
        self.min_sell_level_entry.insert(0, "12")
        
        tk.Label(
            min_sell_section,
            text="(+12 이하는 판매 이익 적음)",
            bg='white',
            fg='#666',
            font=('AppleGothic', 10)
        ).pack(side=tk.LEFT, padx=5)
        
        # === 전략 파라미터 프레임 ===
        self.dual_params_frame = tk.LabelFrame(
            self.strategy_frame,
            text="이중 임계값 파라미터",
            bg='white',
            fg='#333',
            font=('AppleGothic', 10, 'bold'),
            relief=tk.GROOVE,
            bd=1
        )
        self.dual_params_frame.pack(fill=tk.X, pady=10, padx=5)
        
        dual_inner = tk.Frame(self.dual_params_frame, bg='white')
        dual_inner.pack(fill=tk.X, padx=10, pady=10)
        
        # 하한 비율
        lower_row = tk.Frame(dual_inner, bg='white')
        lower_row.pack(fill=tk.X, pady=2)
        
        tk.Label(
            lower_row,
            text="하한 비율:",
            bg='white',
            font=('AppleGothic', 11),
            width=10,
            anchor='w'
        ).pack(side=tk.LEFT)
        
        self.lower_threshold_entry = tk.Entry(
            lower_row,
            font=('AppleGothic', 11),
            width=6,
            relief=tk.SOLID,
            bd=1
        )
        self.lower_threshold_entry.pack(side=tk.LEFT)
        self.lower_threshold_entry.insert(0, "0.2")
        
        tk.Label(
            lower_row,
            text="(기대 비용의 70% 미만 소모 시 판매)",
            bg='white',
            fg='#666',
            font=('AppleGothic', 9)
        ).pack(side=tk.LEFT, padx=5)
        
        # 상한 비율
        upper_row = tk.Frame(dual_inner, bg='white')
        upper_row.pack(fill=tk.X, pady=2)
        
        tk.Label(
            upper_row,
            text="상한 비율:",
            bg='white',
            font=('AppleGothic', 11),
            width=10,
            anchor='w'
        ).pack(side=tk.LEFT)
        
        self.upper_threshold_entry = tk.Entry(
            upper_row,
            font=('AppleGothic', 11),
            width=6,
            relief=tk.SOLID,
            bd=1
        )
        self.upper_threshold_entry.pack(side=tk.LEFT)
        self.upper_threshold_entry.insert(0, "3.0")
        
        tk.Label(
            upper_row,
            text="(130% 초과 소모 시 본전 각오로 계속)",
            bg='white',
            fg='#666',
            font=('AppleGothic', 9)
        ).pack(side=tk.LEFT, padx=5)
        
        # 목표 지향 파라미터
        self.target_params_frame = tk.LabelFrame(
            self.strategy_frame,
            text="목표 지향 파라미터",
            bg='white',
            fg='#333',
            font=('AppleGothic', 10, 'bold'),
            relief=tk.GROOVE,
            bd=1
        )
        
        target_inner = tk.Frame(self.target_params_frame, bg='white')
        target_inner.pack(fill=tk.X, padx=10, pady=10)
        
        profit_row = tk.Frame(target_inner, bg='white')
        profit_row.pack(fill=tk.X, pady=2)
        
        tk.Label(
            profit_row,
            text="이익 임계값:",
            bg='white',
            font=('AppleGothic', 11),
            width=10,
            anchor='w'
        ).pack(side=tk.LEFT)
        
        self.profit_threshold_entry = tk.Entry(
            profit_row,
            font=('AppleGothic', 11),
            width=6,
            relief=tk.SOLID,
            bd=1
        )
        self.profit_threshold_entry.pack(side=tk.LEFT)
        self.profit_threshold_entry.insert(0, "0.5")
        
        tk.Label(
            profit_row,
            text="(기대 비용의 30% 이상 이익 시 판매)",
            bg='white',
            fg='#666',
            font=('AppleGothic', 9)
        ).pack(side=tk.LEFT, padx=5)
        
        # 적응형 전략 파라미터
        self.adaptive_params_frame = tk.LabelFrame(
            self.strategy_frame,
            text="적응형 전략 파라미터",
            bg='white',
            fg='#333',
            font=('AppleGothic', 10, 'bold'),
            relief=tk.GROOVE,
            bd=1
        )
        
        adaptive_inner = tk.Frame(self.adaptive_params_frame, bg='white')
        adaptive_inner.pack(fill=tk.X, padx=10, pady=10)
        
        # 설명
        tk.Label(
            adaptive_inner,
            text="골드에 따라 목표/판매 레벨 자동 조정",
            bg='white',
            fg='#666',
            font=('AppleGothic', 9)
        ).pack(anchor=tk.W)
        
        # 하한 비율
        adaptive_lower_row = tk.Frame(adaptive_inner, bg='white')
        adaptive_lower_row.pack(fill=tk.X, pady=2)
        
        tk.Label(
            adaptive_lower_row,
            text="하한 비율:",
            bg='white',
            font=('AppleGothic', 11),
            width=10,
            anchor='w'
        ).pack(side=tk.LEFT)
        
        self.adaptive_lower_entry = tk.Entry(
            adaptive_lower_row,
            font=('AppleGothic', 11),
            width=6,
            relief=tk.SOLID,
            bd=1
        )
        self.adaptive_lower_entry.pack(side=tk.LEFT)
        self.adaptive_lower_entry.insert(0, "0.2")
        
        # 상한 비율
        adaptive_upper_row = tk.Frame(adaptive_inner, bg='white')
        adaptive_upper_row.pack(fill=tk.X, pady=2)
        
        tk.Label(
            adaptive_upper_row,
            text="상한 비율:",
            bg='white',
            font=('AppleGothic', 11),
            width=10,
            anchor='w'
        ).pack(side=tk.LEFT)
        
        self.adaptive_upper_entry = tk.Entry(
            adaptive_upper_row,
            font=('AppleGothic', 11),
            width=6,
            relief=tk.SOLID,
            bd=1
        )
        self.adaptive_upper_entry.pack(side=tk.LEFT)
        self.adaptive_upper_entry.insert(0, "3.0")
        
        # 동적 레벨 체크박스
        self.enable_dynamic_levels_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            adaptive_inner,
            text="동적 레벨 조정 (골드에 따라 목표/판매 레벨 변경)",
            variable=self.enable_dynamic_levels_var,
            bg='white',
            font=('AppleGothic', 10)
        ).pack(anchor=tk.W, pady=2)
        
        # 파산 방지 체크박스
        self.enable_bankruptcy_protection_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            adaptive_inner,
            text="파산 방지 (골드 부족 시 강제 판매)",
            variable=self.enable_bankruptcy_protection_var,
            bg='white',
            font=('AppleGothic', 10)
        ).pack(anchor=tk.W, pady=2)
        
        # 동적 레벨 설정 표시
        level_info_frame = tk.Frame(adaptive_inner, bg='#f5f5f5')
        level_info_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(
            level_info_frame,
            text="📊 골드별 자동 설정:\n"
                 "  500만G↑: 목표+16, 판매≥+13\n"
                 "  200만G↑: 목표+15, 판매≥+12\n"
                 "   50만G↑: 목표+14, 판매≥+11\n"
                 "   10만G↑: 목표+13, 판매≥+10",
            bg='#f5f5f5',
            fg='#333',
            font=('AppleGothic', 9),
            justify=tk.LEFT
        ).pack(anchor=tk.W, padx=5, pady=3)
        
        # === 공통 설정 ===
        common_frame = tk.LabelFrame(
            main_frame,
            text="공통 설정",
            bg='white',
            fg='black',
            font=('AppleGothic', 11, 'bold'),
            relief=tk.GROOVE,
            bd=2
        )
        common_frame.pack(fill=tk.X, pady=15)
        
        common_inner = tk.Frame(common_frame, bg='white')
        common_inner.pack(fill=tk.X, padx=10, pady=10)
        
        # 최소 골드
        gold_section = tk.Frame(common_inner, bg='white')
        gold_section.pack(fill=tk.X, pady=3)
        
        tk.Label(
            gold_section,
            text="최소 골드:",
            bg='white',
            fg='black',
            font=('AppleGothic', 12),
            width=12,
            anchor='w'
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.min_gold_entry = tk.Entry(
            gold_section,
            font=('AppleGothic', 12),
            bg='white',
            fg='black',
            width=12,
            relief=tk.SOLID,
            bd=2
        )
        self.min_gold_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.min_gold_entry.insert(0, "0")
        
        tk.Label(
            gold_section,
            text="G (0이면 비활성화)",
            bg='white',
            fg='#666',
            font=('AppleGothic', 10)
        ).pack(side=tk.LEFT)
        
        # 응답 대기 시간
        interval_section = tk.Frame(common_inner, bg='white')
        interval_section.pack(fill=tk.X, pady=3)
        
        tk.Label(
            interval_section,
            text="응답 대기 시간:",
            bg='white',
            fg='black',
            font=('AppleGothic', 12),
            width=12,
            anchor='w'
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.wait_interval_entry = tk.Entry(
            interval_section,
            font=('AppleGothic', 12),
            bg='white',
            fg='black',
            width=6,
            relief=tk.SOLID,
            bd=2
        )
        self.wait_interval_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.wait_interval_entry.insert(0, "15")
        
        tk.Label(
            interval_section,
            text="초",
            bg='white',
            fg='black',
            font=('AppleGothic', 12)
        ).pack(side=tk.LEFT)
        
        # === 버튼 섹션 ===
        button_section = tk.Frame(main_frame, bg='white')
        button_section.pack(pady=15)
        
        self.start_button = tk.Button(
            button_section,
            text="▶ 시작",
            command=self.start_automation,
            width=12,
            height=2,
            font=('AppleGothic', 13, 'bold'),
            bg='#4CAF50',
            fg='white',
            activebackground='#45a049',
            activeforeground='white',
            relief=tk.RAISED,
            bd=3,
            cursor='hand2'
        )
        self.start_button.pack(side=tk.LEFT, padx=10)
        
        self.stop_button = tk.Button(
            button_section,
            text="■ 중지",
            command=self.stop_automation,
            state=tk.DISABLED,
            width=12,
            height=2,
            font=('AppleGothic', 13, 'bold'),
            bg='#f44336',
            fg='white',
            disabledforeground='#cccccc',
            activebackground='#da190b',
            activeforeground='white',
            relief=tk.RAISED,
            bd=3,
            cursor='hand2'
        )
        self.stop_button.pack(side=tk.LEFT, padx=10)
        
        # === 상태 섹션 ===
        status_frame = tk.LabelFrame(
            main_frame,
            text="상태",
            bg='white',
            fg='black',
            font=('AppleGothic', 11, 'bold'),
            relief=tk.GROOVE,
            bd=2
        )
        status_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.status_label = tk.Label(
            status_frame,
            text="대기 중...",
            bg='white',
            fg='#666666',
            font=('AppleGothic', 12),
            pady=10
        )
        self.status_label.pack()
        
        # 안내 메시지
        tk.Label(
            main_frame,
            text="※ macOS 손쉬운 사용 및 화면 녹화 권한 필요",
            bg='white',
            fg='#FF5722',
            font=('AppleGothic', 9)
        ).pack()
        
        tk.Label(
            main_frame,
            text="※ 중지 버튼 또는 화면 모서리로 마우스 이동 시 중지",
            bg='white',
            fg='#2196F3',
            font=('AppleGothic', 9)
        ).pack(pady=(2, 0))
        
        # 초기 상태 설정
        self.toggle_mode()
        self.toggle_strategy_params()
        
    def toggle_mode(self):
        """모드 전환 시 UI 업데이트"""
        if self.mode_var.get() == "simple":
            self.simple_frame.pack(fill=tk.X, after=self.simple_frame.master.winfo_children()[1])
            self.strategy_frame.pack_forget()
        else:
            self.simple_frame.pack_forget()
            self.strategy_frame.pack(fill=tk.X)
            self.toggle_strategy_params()
    
    def toggle_strategy_params(self):
        """전략 선택 시 파라미터 UI 업데이트"""
        strategy = self.strategy_var.get()
        
        # 모든 파라미터 프레임 숨기기
        self.dual_params_frame.pack_forget()
        self.target_params_frame.pack_forget()
        self.adaptive_params_frame.pack_forget()
        
        # 선택된 전략에 따라 해당 프레임 표시
        if strategy == "dual_threshold":
            self.dual_params_frame.pack(fill=tk.X, pady=10, padx=5)
        elif strategy == "target_oriented":
            self.target_params_frame.pack(fill=tk.X, pady=10, padx=5)
        elif strategy == "adaptive":
            self.adaptive_params_frame.pack(fill=tk.X, pady=10, padx=5)
            
    def start_automation(self):
        """자동화 시작"""
        mode = self.mode_var.get()
        
        # 공통 파라미터 파싱
        try:
            min_gold_str = self.min_gold_entry.get().strip().replace(',', '')
            min_gold = int(min_gold_str) if min_gold_str else 0
        except ValueError:
            messagebox.showerror("오류", "올바른 골드 값을 입력해주세요.")
            return
        
        try:
            wait_interval = int(self.wait_interval_entry.get())
            if wait_interval < 1:
                raise ValueError("대기 시간은 1초 이상이어야 합니다.")
        except ValueError as e:
            messagebox.showerror("오류", f"올바른 대기 시간을 입력해주세요.\n{e}")
            return
        
        if mode == "simple":
            # 단순 모드
            target_text = self.target_text_entry.get().strip()
            
            if not target_text and min_gold == 0:
                messagebox.showerror("오류", "찾을 텍스트 또는 최소 골드 중 하나는 입력해주세요.")
                return
            
            conditions = []
            if target_text:
                conditions.append(f"• 찾을 텍스트: '{target_text}'")
            if min_gold > 0:
                conditions.append(f"• 최소 골드: {min_gold:,}G")
            conditions.append(f"• 응답 대기 시간: {wait_interval}초")
            
            confirm_msg = "다음 설정으로 자동화를 시작합니다:\n\n" + "\n".join(conditions)
            confirm_msg += "\n\n카카오톡 대화창이 열려 있는지 확인하세요.\n계속하시겠습니까?"
            
            if not messagebox.askyesno("시작 확인", confirm_msg):
                return
            
            self.automation = KakaoAutomation(target_text, wait_interval, min_gold)
            
        else:
            # 전략 모드
            try:
                target_level = int(self.target_level_entry.get().strip())
                min_sell_level = int(self.min_sell_level_entry.get().strip())
            except ValueError:
                messagebox.showerror("오류", "레벨은 숫자로 입력해주세요.")
                return
            
            strategy_type_str = self.strategy_var.get()
            if strategy_type_str == "dual_threshold":
                strategy_type = StrategyType.DUAL_THRESHOLD
            elif strategy_type_str == "target_oriented":
                strategy_type = StrategyType.TARGET_ORIENTED
            else:
                strategy_type = StrategyType.ADAPTIVE
            
            # 전략 파라미터 파싱
            try:
                if strategy_type == StrategyType.DUAL_THRESHOLD:
                    lower = float(self.lower_threshold_entry.get().strip())
                    upper = float(self.upper_threshold_entry.get().strip())
                    strategy = create_strategy(strategy_type, lower_threshold=lower, upper_threshold=upper)
                    param_str = f"하한: {lower}, 상한: {upper}"
                    strategy_name = "이중 임계값"
                elif strategy_type == StrategyType.TARGET_ORIENTED:
                    profit = float(self.profit_threshold_entry.get().strip())
                    strategy = create_strategy(strategy_type, profit_threshold=profit)
                    param_str = f"이익 임계값: {profit}"
                    strategy_name = "목표 지향"
                else:  # ADAPTIVE
                    lower = float(self.adaptive_lower_entry.get().strip())
                    upper = float(self.adaptive_upper_entry.get().strip())
                    enable_dynamic = self.enable_dynamic_levels_var.get()
                    enable_bankruptcy = self.enable_bankruptcy_protection_var.get()
                    strategy = create_strategy(
                        strategy_type,
                        lower_threshold=lower,
                        upper_threshold=upper,
                        enable_dynamic_levels=enable_dynamic,
                        enable_bankruptcy_protection=enable_bankruptcy
                    )
                    features = []
                    if enable_dynamic:
                        features.append("동적 레벨")
                    if enable_bankruptcy:
                        features.append("파산 방지")
                    param_str = f"하한: {lower}, 상한: {upper}, 기능: {', '.join(features) if features else '없음'}"
                    strategy_name = "적응형"
            except ValueError:
                messagebox.showerror("오류", "파라미터는 숫자로 입력해주세요.")
                return
            
            conditions = [
                f"• 전략: {strategy_name}",
                f"• 파라미터: {param_str}",
                f"• 목표 레벨: +{target_level}",
                f"• 판매 최소 레벨: +{min_sell_level}",
            ]
            if min_gold > 0:
                conditions.append(f"• 최소 골드: {min_gold:,}G")
            conditions.append(f"• 응답 대기 시간: {wait_interval}초")
            
            confirm_msg = "다음 설정으로 전략 자동화를 시작합니다:\n\n" + "\n".join(conditions)
            confirm_msg += "\n\n⚠️ 전략에 따라 자동 판매가 실행됩니다!\n계속하시겠습니까?"
            
            if not messagebox.askyesno("시작 확인", confirm_msg):
                return
            
            self.automation = StrategyAutomation(
                strategy=strategy,
                target_level=target_level,
                min_sell_level=min_sell_level,
                min_gold=min_gold,
                wait_interval=wait_interval
            )
        
        # 스레드 시작
        self.thread = threading.Thread(target=self.run_automation, daemon=True)
        self.thread.start()
        
        # UI 상태 변경
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.update_status("실행 중...", "green")
        self.disable_inputs()
        
    def run_automation(self):
        """자동화 실행 (별도 스레드)"""
        try:
            self.automation.run()
            self.window.after(0, lambda: self.update_status("✓ 완료!", "blue"))
            self.window.after(0, lambda: messagebox.showinfo("완료", "자동화가 완료되었습니다!"))
        except Exception as e:
            self.window.after(0, lambda: self.update_status("✗ 오류 발생", "red"))
            self.window.after(0, lambda: messagebox.showerror("오류", str(e)))
        finally:
            self.window.after(0, self.reset_ui)
            
    def stop_automation(self):
        """자동화 중지"""
        if self.automation:
            self.automation.stop()
            self.update_status("중지됨", "orange")
            
    def update_status(self, text: str, color: str):
        """상태 업데이트"""
        self.status_label.config(text=text, fg=color)
    
    def disable_inputs(self):
        """입력 필드 비활성화"""
        self.target_text_entry.config(state=tk.DISABLED)
        self.min_gold_entry.config(state=tk.DISABLED)
        self.wait_interval_entry.config(state=tk.DISABLED)
        self.target_level_entry.config(state=tk.DISABLED)
        self.min_sell_level_entry.config(state=tk.DISABLED)
        self.lower_threshold_entry.config(state=tk.DISABLED)
        self.upper_threshold_entry.config(state=tk.DISABLED)
        self.profit_threshold_entry.config(state=tk.DISABLED)
        self.adaptive_lower_entry.config(state=tk.DISABLED)
        self.adaptive_upper_entry.config(state=tk.DISABLED)
    
    def enable_inputs(self):
        """입력 필드 활성화"""
        self.target_text_entry.config(state=tk.NORMAL)
        self.min_gold_entry.config(state=tk.NORMAL)
        self.wait_interval_entry.config(state=tk.NORMAL)
        self.target_level_entry.config(state=tk.NORMAL)
        self.min_sell_level_entry.config(state=tk.NORMAL)
        self.lower_threshold_entry.config(state=tk.NORMAL)
        self.upper_threshold_entry.config(state=tk.NORMAL)
        self.profit_threshold_entry.config(state=tk.NORMAL)
        self.adaptive_lower_entry.config(state=tk.NORMAL)
        self.adaptive_upper_entry.config(state=tk.NORMAL)
        
    def reset_ui(self):
        """UI 초기화"""
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.enable_inputs()
        
    def run(self):
        """GUI 실행"""
        self.window.mainloop()
