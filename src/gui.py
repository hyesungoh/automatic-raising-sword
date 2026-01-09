import tkinter as tk
from tkinter import messagebox
import threading
from automation import KakaoAutomation


class AutomationGUI:
    """카카오톡 자동화 GUI 클래스"""
    
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("자동 검키우기")
        self.window.geometry("500x450")
        self.window.resizable(False, False)
        
        # 흰색 배경 강제
        self.window.configure(bg='white')
        
        self.automation = None
        self.thread = None
        
        self.create_widgets()
        
    def create_widgets(self):
        """GUI 위젯 생성"""
        # 메인 프레임
        main_frame = tk.Frame(self.window, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # 제목
        title_label = tk.Label(
            main_frame,
            text="자동 검키우기",
            bg='white',
            fg='black',
            font=('AppleGothic', 20, 'bold')
        )
        title_label.pack(pady=(0, 10))
        
        # 설명
        desc_label = tk.Label(
            main_frame,
            text="'/ → Enter → Enter'를 반복 입력하고\n조건 충족 시 자동으로 중지합니다.",
            bg='white',
            fg='#555555',
            font=('AppleGothic', 11),
            justify=tk.CENTER
        )
        desc_label.pack(pady=(0, 25))
        
        # === 찾을 텍스트 섹션 ===
        text_section = tk.Frame(main_frame, bg='white')
        text_section.pack(fill=tk.X, pady=(0, 15))
        
        # 라벨
        text_label = tk.Label(
            text_section,
            text="찾을 텍스트:",
            bg='white',
            fg='black',
            font=('AppleGothic', 13),
            width=12,
            anchor='w'
        )
        text_label.pack(side=tk.LEFT, padx=(0, 10))
        
        # 입력창
        self.target_text_entry = tk.Entry(
            text_section,
            font=('AppleGothic', 13),
            bg='white',
            fg='black',
            insertbackground='black',
            relief=tk.SOLID,
            bd=2,
            highlightbackground='#cccccc',
            highlightcolor='#4CAF50',
            highlightthickness=1
        )
        self.target_text_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.target_text_entry.focus()
        
        # === 최소 골드 섹션 ===
        gold_section = tk.Frame(main_frame, bg='white')
        gold_section.pack(fill=tk.X, pady=(0, 15))
        
        # 라벨
        gold_label = tk.Label(
            gold_section,
            text="최소 골드:",
            bg='white',
            fg='black',
            font=('AppleGothic', 13),
            width=12,
            anchor='w'
        )
        gold_label.pack(side=tk.LEFT, padx=(0, 10))
        
        # 입력창
        self.min_gold_entry = tk.Entry(
            gold_section,
            font=('AppleGothic', 13),
            bg='white',
            fg='black',
            insertbackground='black',
            relief=tk.SOLID,
            bd=2,
            width=15,
            highlightbackground='#cccccc',
            highlightcolor='#4CAF50',
            highlightthickness=1
        )
        self.min_gold_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.min_gold_entry.insert(0, "0")
        
        # "G" 라벨 및 안내
        tk.Label(
            gold_section,
            text="G",
            bg='white',
            fg='black',
            font=('AppleGothic', 13)
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        tk.Label(
            gold_section,
            text="(0이면 비활성화)",
            bg='white',
            fg='#999999',
            font=('AppleGothic', 10)
        ).pack(side=tk.LEFT)
        
        # === 응답 대기 시간 섹션 ===
        interval_section = tk.Frame(main_frame, bg='white')
        interval_section.pack(fill=tk.X, pady=(0, 30))
        
        # 라벨
        interval_label = tk.Label(
            interval_section,
            text="응답 대기 시간:",
            bg='white',
            fg='black',
            font=('AppleGothic', 13),
            width=12,
            anchor='w'
        )
        interval_label.pack(side=tk.LEFT, padx=(0, 10))
        
        # 입력창
        self.wait_interval_entry = tk.Entry(
            interval_section,
            font=('AppleGothic', 13),
            bg='white',
            fg='black',
            insertbackground='black',
            relief=tk.SOLID,
            bd=2,
            width=8,
            highlightbackground='#cccccc',
            highlightcolor='#4CAF50',
            highlightthickness=1
        )
        self.wait_interval_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.wait_interval_entry.insert(0, "3")
        
        # "초" 라벨
        sec_label = tk.Label(
            interval_section,
            text="초",
            bg='white',
            fg='black',
            font=('AppleGothic', 13)
        )
        sec_label.pack(side=tk.LEFT)
        
        # === 버튼 섹션 ===
        button_section = tk.Frame(main_frame, bg='white')
        button_section.pack(pady=(10, 25))
        
        # 시작 버튼
        self.start_button = tk.Button(
            button_section,
            text="▶ 시작",
            command=self.start_automation,
            width=15,
            height=2,
            font=('AppleGothic', 14, 'bold'),
            bg='#4CAF50',
            fg='white',
            activebackground='#45a049',
            activeforeground='white',
            relief=tk.RAISED,
            bd=3,
            cursor='hand2',
            highlightthickness=0
        )
        self.start_button.pack(side=tk.LEFT, padx=10)
        
        # 중지 버튼
        self.stop_button = tk.Button(
            button_section,
            text="■ 중지",
            command=self.stop_automation,
            state=tk.DISABLED,
            width=15,
            height=2,
            font=('AppleGothic', 14, 'bold'),
            bg='#f44336',
            fg='white',
            disabledforeground='#cccccc',
            activebackground='#da190b',
            activeforeground='white',
            relief=tk.RAISED,
            bd=3,
            cursor='hand2',
            highlightthickness=0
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
        status_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        self.status_label = tk.Label(
            status_frame,
            text="대기 중...",
            bg='white',
            fg='#666666',
            font=('AppleGothic', 13),
            pady=15
        )
        self.status_label.pack()
        
        # 안내 메시지
        info_label1 = tk.Label(
            main_frame,
            text="※ macOS 손쉬운 사용 및 화면 녹화 권한 필요",
            bg='white',
            fg='#FF5722',
            font=('AppleGothic', 10)
        )
        info_label1.pack()
        
        info_label2 = tk.Label(
            main_frame,
            text="※ 중지 버튼 또는 화면 모서리로 마우스 이동 시 중지",
            bg='white',
            fg='#2196F3',
            font=('AppleGothic', 10)
        )
        info_label2.pack(pady=(3, 0))
        
    def start_automation(self):
        """자동화 시작"""
        target_text = self.target_text_entry.get().strip()
        
        try:
            min_gold_str = self.min_gold_entry.get().strip().replace(',', '')
            min_gold = int(min_gold_str) if min_gold_str else 0
        except ValueError:
            messagebox.showerror("오류", "올바른 골드 값을 입력해주세요.")
            return
        
        # 최소 하나의 조건은 있어야 함
        if not target_text and min_gold == 0:
            messagebox.showerror("오류", "찾을 텍스트 또는 최소 골드 중 하나는 입력해주세요.")
            return
        
        try:
            wait_interval = int(self.wait_interval_entry.get())
            if wait_interval < 1:
                raise ValueError("대기 시간은 1초 이상이어야 합니다.")
        except ValueError as e:
            messagebox.showerror("오류", f"올바른 대기 시간을 입력해주세요.\n{e}")
            return
        
        # 확인 메시지 구성
        conditions = []
        if target_text:
            conditions.append(f"• 찾을 텍스트: '{target_text}'")
        if min_gold > 0:
            conditions.append(f"• 최소 골드: {min_gold:,}G")
        conditions.append(f"• 응답 대기 시간: {wait_interval}초")
        
        confirm_msg = "다음 설정으로 자동화를 시작합니다:\n\n" + "\n".join(conditions)
        confirm_msg += "\n\n카카오톡 대화창이 열려 있는지 확인하세요.\n계속하시겠습니까?"
        
        response = messagebox.askyesno("시작 확인", confirm_msg)
        
        if not response:
            return
        
        # 자동화 객체 생성
        self.automation = KakaoAutomation(target_text, wait_interval, min_gold)
        
        # 별도 스레드에서 실행
        self.thread = threading.Thread(target=self.run_automation, daemon=True)
        self.thread.start()
        
        # UI 상태 변경
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.target_text_entry.config(state=tk.DISABLED)
        self.min_gold_entry.config(state=tk.DISABLED)
        self.wait_interval_entry.config(state=tk.DISABLED)
        self.update_status("실행 중...", "green")
        
    def run_automation(self):
        """자동화 실행 (별도 스레드)"""
        try:
            self.automation.run()
            self.window.after(0, lambda: self.update_status("✓ 완료!", "blue"))
            # 완료 메시지 구성
            def show_completion():
                msg = "자동화가 완료되었습니다!\n\n"
                if self.automation.use_text_check and self.automation.target_text:
                    msg += f"✓ 타겟 텍스트 '{self.automation.target_text}' 발견\n"
                if self.automation.use_gold_check:
                    msg += f"✓ 골드 조건 달성\n"
                messagebox.showinfo("완료", msg)
            
            self.window.after(0, show_completion)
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
        
    def reset_ui(self):
        """UI 초기화"""
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.target_text_entry.config(state=tk.NORMAL)
        self.min_gold_entry.config(state=tk.NORMAL)
        self.wait_interval_entry.config(state=tk.NORMAL)
        
    def run(self):
        """GUI 실행"""
        self.window.mainloop()
