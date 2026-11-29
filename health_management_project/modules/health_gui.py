"""
프로젝트명: 건강관리 프로그램
파일명: health_gui.py
설명: GUI 시각화 및 이벤트 연동
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from modules.health_db import HealthData, HealthDB
from modules.health_logic import HealthManager
from tkinter import filedialog


class HealthManagerGUI:

    def __init__(self, root):

        # 기본 화면 설정
        self.root = root
        self.root.title("건강관리 프로그램")
        self.root.geometry("1100x700")
        self.root.configure(bg="white")

        # 모듈 1, 2 객체 생성
        self.db = HealthDB()
        self.manager = HealthManager()

        # 프로그램 화면 구성
        self.create_widgets()
    
    def create_widgets(self):

        # 전체 화면 프레임
        main_frame = tk.Frame(self.root, bg="white")
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)

        # 상단 제목
        title = tk.Label(
            main_frame,
            text="건강관리 프로그램",
            font=("맑은 고딕", 24, "bold"),
            bg="#2E8B57",
            fg="white",
            pady=15
        )
        title.pack(fill="x")

        # 본문 영역
        content = tk.Frame(main_frame, bg="white")
        content.pack(fill="both", expand=True, pady=15)

        # 왼쪽 기능 메뉴
        menu_frame = tk.Frame(content, bg="#E8F5E9", width=180)
        menu_frame.pack(side="left", fill="y", padx=(0, 15))
        menu_frame.pack_propagate(False)

        menu_title = tk.Label(
            menu_frame,
            text="기능 메뉴",
            font=("맑은 고딕", 15, "bold"),
            bg="#E8F5E9",
            fg="#2E8B57"
        )
        menu_title.pack(pady=15)

        buttons = [
            ("건강정보 추가", self.add_health),
            ("목록 조회", self.show_all_health),
            ("상세 조회", self.show_detail),
            ("건강정보 수정", self.update_health),
            ("건강정보 삭제", self.delete_health),
            ("건강정보 통계", self.show_statistics),
            ("파일 불러오기", self.load_file),
            ("파일 내보내기", self.save_file)
        ]

        for name, command in buttons:
            tk.Button(
                menu_frame,
                text=name,
                command=command,
                font=("맑은 고딕", 10),
                bg="white",
                fg="#2E8B57",
                width=18,
                relief="solid",
                bd=1
            ).pack(pady=5, padx=10)

        # 오른쪽 화면
        right_frame = tk.Frame(content, bg="white")
        right_frame.pack(side="left", fill="both", expand=True)

        # 환자 정보 제목
        tk.Label(
            right_frame,
            text="환자 정보 목록",
            font=("맑은 고딕", 16, "bold"),
            bg="white",
            fg="#2E8B57"
        ).pack(anchor="w", pady=5)

        # 환자 정보 테이블
        columns = (
            "ID", "이름", "출생년도", "성별",
            "키", "몸무게", "BMI", "비만도"
        )

        self.tree = ttk.Treeview(
            right_frame,
            columns=columns,
            show="headings",
            height=12
        )

        for column in columns:
            self.tree.heading(column, text=column)
            self.tree.column(column, width=85, anchor="center")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.select_health)

        # 건강정보 통계 제목
        tk.Label(
            right_frame,
            text="건강정보 통계",
            font=("맑은 고딕", 16, "bold"),
            bg="white",
            fg="#2E8B57"
        ).pack(anchor="w", pady=(15, 5))

        # 통계 표시 영역
        stats_frame = tk.Frame(right_frame, bg="#E8F5E9")
        stats_frame.pack(fill="x", pady=5)

        self.stat_labels = {}

        stats = [
            ("전체 환자 수", "total"),
            ("평균 키", "avg_height"),
            ("평균 몸무게", "avg_weight"),
            ("평균 BMI", "avg_bmi"),
            ("키 표준편차", "std_height"),
            ("몸무게 표준편차", "std_weight"),
            ("BMI 표준편차", "std_bmi")
        ]

        for i, (name, key) in enumerate(stats):
            label = tk.Label(
                stats_frame,
                text=f"{name}: 0",
                font=("맑은 고딕", 10),
                bg="#E8F5E9",
                fg="#333333",
                padx=10,
                pady=10
            )
            label.grid(row=i // 4, column=i % 4, sticky="w")
            self.stat_labels[key] = label

        
    def add_health(self):

        # 환자 정보 입력창
        window = tk.Toplevel(self.root)
        window.title("건강정보 추가")
        window.geometry("350x350")
        window.configure(bg="white")

        entries = {}

        fields = ["이름", "출생년도", "성별", "키", "몸무게"]

        for i, field in enumerate(fields):
            tk.Label(
                window,
                text=field,
                bg="white"
            ).grid(row=i, column=0, padx=15, pady=10)

            entry = tk.Entry(window)
            entry.grid(row=i, column=1, padx=15, pady=10)

            entries[field] = entry

        def save():

            try:
                name = entries["이름"].get()
                birth_year = int(entries["출생년도"].get())
                gender = entries["성별"].get()
                height = float(entries["키"].get())
                weight = float(entries["몸무게"].get())

                patient_id = self.db.next_id

                health = HealthData(
                    patient_id, name, birth_year, gender,
                    height, weight, 0, ""
                )

                if self.manager.add_health(health):

                    self.db.next_id += 1
                    self.refresh_table()

                    messagebox.showinfo("완료", "건강정보가 추가되었습니다.")
                    window.destroy()

                else:
                    messagebox.showwarning(
                        "입력 오류",
                        "정보를 확인하거나 중복 환자인지 확인하세요."
                    )

            except ValueError:
                messagebox.showerror(
                    "입력 오류",
                    "숫자 항목을 올바르게 입력하세요."
                )

        tk.Button(
            window,
            text="등록",
            command=save,
            bg="#2E8B57",
            fg="white"
        ).grid(row=5, column=0, columnspan=2, pady=20)

    def refresh_table(self):

        # 기존 테이블 내용 삭제
        for item in self.tree.get_children():
            self.tree.delete(item)

        # 전체 환자 정보 표시
        for health in self.manager.get_all_health():

            self.tree.insert(
                "",
                "end",
                values=(
                    health.patient_id,
                    health.name,
                    health.birth_year,
                    health.gender,
                    health.height,
                    health.weight,
                    health.bmi,
                    health.obesity_status
                )
            )

        self.show_statistics()
    def show_all_health(self):

        self.refresh_table()

    def show_statistics(self):

        # 모듈 2에서 통계 계산
        stats = self.manager.get_statistics()

        # 등록된 환자가 없는 경우
        if stats is None:
            stats = {
                "total": 0,
                "avg_height": 0,
                "avg_weight": 0,
                "avg_bmi": 0,
                "std_height": 0,
                "std_weight": 0,
                "std_bmi": 0
            }

        # 통계 화면 갱신
        names = {
            "total": "전체 환자 수",
            "avg_height": "평균 키",
            "avg_weight": "평균 몸무게",
            "avg_bmi": "평균 BMI",
            "std_height": "키 표준편차",
            "std_weight": "몸무게 표준편차",
            "std_bmi": "BMI 표준편차"
        }

        for key, value in stats.items():

            self.stat_labels[key].config(
                text=f"{names[key]}: {value}"
            )

    def select_health(self, event):

        selected = self.tree.selection()

        if not selected:
            return

        # 선택한 환자 ID 가져오기
        values = self.tree.item(selected[0], "values")

        self.selected_patient_id = int(values[0])

    def show_detail(self):

        if not hasattr(self, "selected_patient_id"):
            messagebox.showwarning("알림", "환자를 먼저 선택해 주세요.")
            return

        health = self.manager.find_health(self.selected_patient_id)

        if health is None:
            messagebox.showerror("오류", "환자 정보를 찾을 수 없습니다.")
            return

        messagebox.showinfo(
            "환자 상세 정보",
            f"환자 ID: {health.patient_id}\n"
            f"이름: {health.name}\n"
            f"출생년도: {health.birth_year}\n"
            f"성별: {health.gender}\n"
            f"키: {health.height}cm\n"
            f"몸무게: {health.weight}kg\n"
            f"BMI: {health.bmi}\n"
            f"비만도: {health.obesity_status}"
        )

    def update_health(self):

        if not hasattr(self, "selected_patient_id"):
            messagebox.showwarning("알림", "수정할 환자를 먼저 선택해 주세요.")
            return

        health = self.manager.find_health(self.selected_patient_id)

        if health is None:
            messagebox.showerror("오류", "환자 정보를 찾을 수 없습니다.")
            return

        weight = simpledialog.askfloat(
            "건강정보 수정",
            "새로운 몸무게를 입력하세요:",
            initialvalue=health.weight
        )

        if weight is None:
            return

        if self.manager.update_health(self.selected_patient_id, weight=weight):
            self.refresh_table()
            messagebox.showinfo("완료", "건강정보가 수정되었습니다.")
        else:
            messagebox.showerror("오류", "건강정보 수정에 실패했습니다.")

    def delete_health(self):

        if not hasattr(self, "selected_patient_id"):
            messagebox.showwarning("알림", "삭제할 환자를 먼저 선택해 주세요.")
            return

        result = messagebox.askyesno(
            "삭제 확인",
            "선택한 환자 정보를 삭제하시겠습니까?"
        )

        if not result:
            return

        if self.manager.delete_health(self.selected_patient_id):
            del self.selected_patient_id
            self.refresh_table()
            messagebox.showinfo("완료", "환자 정보가 삭제되었습니다.")
        else:
            messagebox.showerror("오류", "환자 정보 삭제에 실패했습니다.")

    def load_file(self):

        file_type = simpledialog.askstring(
            "파일 불러오기",
            "불러올 파일 형식을 입력하세요.\n(json / csv / txt / pickle)"
        )

        if file_type is None:
            return

        file_type = file_type.lower().strip()

        if file_type not in ["json", "csv", "txt", "pickle"]:
            messagebox.showwarning("오류", "지원하지 않는 파일 형식입니다.")
            return

        try:
            if file_type == "json":
                self.db.load_json()
            elif file_type == "csv":
                self.db.load_csv()
            elif file_type == "txt":
                self.db.load_txt()
            elif file_type == "pickle":
                self.db.load_pickle()

            self.manager.health_list = self.db.health_list
            self.db.next_id = max(
                (h.patient_id for h in self.manager.health_list),
                default=0
            ) + 1

            self.refresh_table()
            messagebox.showinfo("완료", "파일 불러오기가 완료되었습니다.")

        except Exception as e:
            messagebox.showerror("오류", f"파일 불러오기 실패:\n{e}")

    def save_file(self):

        file_type = simpledialog.askstring(
            "파일 내보내기",
            "저장할 파일 형식을 입력하세요.\n(json / csv / txt / pickle)"
        )

        if file_type is None:
            return

        file_type = file_type.lower().strip()

        if file_type not in ["json", "csv", "txt", "pickle"]:
            messagebox.showwarning("오류", "지원하지 않는 파일 형식입니다.")
            return

        try:
            self.db.health_list = self.manager.health_list

            if file_type == "json":
                self.db.save_json()
            elif file_type == "csv":
                self.db.save_csv()
            elif file_type == "txt":
                self.db.save_txt()
            elif file_type == "pickle":
                self.db.save_pickle()

            messagebox.showinfo("완료", "파일 저장이 완료되었습니다.")

        except Exception as e:
            messagebox.showerror("오류", f"파일 저장 실패:\n{e}")