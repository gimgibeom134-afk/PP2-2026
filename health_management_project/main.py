"""
프로젝트명: 건강관리 프로그램
파일명: main.py
설명: 건강관리 프로그램의 실행 및 모듈 연결
"""

import tkinter as tk

from modules.health_gui import HealthManagerGUI


def main():

    # 기본 창 생성
    root = tk.Tk()

    # GUI 프로그램 실행
    app = HealthManagerGUI(root)

    # 프로그램 실행 유지
    root.mainloop()


if __name__ == "__main__":
    main()

# 실행 터미널: python health_management_project/main.py