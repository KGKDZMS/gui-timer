import time
import threading
import sys
import os

class PomodoroTimer:
    def __init__(self):
        self.work_minutes = 25
        self.break_minutes = 5
        self.current_time = 0
        self.is_running = False
        self.is_work_mode = True
        self.timer_thread = None

    def format_time(self, seconds):
        """将秒数格式化为MM:SS格式"""
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"

    def countdown(self):
        """倒计时线程"""
        while self.is_running and self.current_time > 0:
            time.sleep(1)
            self.current_time -= 1
            self.display_timer()

        if self.current_time == 0 and self.is_running:
            self.timer_finished()

    def display_timer(self):
        """显示计时器"""
        # 清屏
        os.system('cls' if os.name == 'nt' else 'clear')

        mode = "WORK TIME" if self.is_work_mode else "BREAK TIME"
        print("\n" + "="*50)
        print(f"POMODORO TIMER - {mode}")
        print("="*50)
        print(f"\nTIME LEFT: {self.format_time(self.current_time)}")
        print("\n" + "-"*50)
        print("Controls:")
        print("  [SPACE] - Start/Pause")
        print("  [P]     - Pause/Resume")
        print("  [R]     - Reset")
        print("  [S]     - Settings")
        print("  [Q]     - Quit")
        print("="*50 + "\n")

    def timer_finished(self):
        """计时器结束处理"""
        self.is_running = False
        mode = "WORK" if self.is_work_mode else "BREAK"

        print("\n" + "*"*20)
        print(f"{mode} SESSION ENDED!")
        print("*"*20 + "\n")

        # 切换模式
        self.is_work_mode = not self.is_work_mode
        if self.is_work_mode:
            self.current_time = self.work_minutes * 60
            print("Starting new work session...")
        else:
            self.current_time = self.break_minutes * 60
            print("Starting new break session...")

        # 等待用户输入
        input("Press Enter to continue...")
        self.start()

    def start(self):
        """开始计时"""
        if not self.is_running:
            self.is_running = True
            self.timer_thread = threading.Thread(target=self.countdown)
            self.timer_thread.start()

    def pause(self):
        """暂停/继续"""
        if self.is_running:
            self.is_running = False
            print("\n[PAUSED] Timer paused")
        else:
            self.is_running = True
            self.timer_thread = threading.Thread(target=self.countdown)
            self.timer_thread.start()

    def reset(self):
        """重置计时器"""
        self.is_running = False
        self.is_work_mode = True
        self.current_time = self.work_minutes * 60
        print("\n[RESET] Timer reset")

    def set_time(self):
        """设置时间"""
        print("\n[SETTINGS] Set Time")
        print(f"Current work time: {self.work_minutes} minutes")
        print(f"Current break time: {self.break_minutes} minutes")

        try:
            work = int(input("Enter work time (minutes): "))
            break_time = int(input("Enter break time (minutes): "))

            if work > 0 and break_time > 0:
                self.work_minutes = work
                self.break_minutes = break_time
                self.current_time = work * 60
                print(f"\n[SUCCESS] Settings updated!")
                print(f"Work time: {work} minutes")
                print(f"Break time: {break_time} minutes")
            else:
                print("[ERROR] Time must be greater than 0!")
        except ValueError:
            print("[ERROR] Please enter valid numbers!")

    def run(self):
        """主循环"""
        print("\n[POMODORO TIMER] Starting...")

        while True:
            self.display_timer()

            # Windows下使用msvcrt进行非阻塞输入
            if os.name == 'nt':
                import msvcrt
                if msvcrt.kbhit():
                    key = msvcrt.getch().decode('utf-8', errors='ignore').lower()
                else:
                    time.sleep(0.1)
                    continue
            else:
                # Unix系统
                import select
                if select.select([sys.stdin], [], [], 0.1)[0]:
                    key = sys.stdin.read(1).lower()
                else:
                    time.sleep(0.1)
                    continue

            if key == 'q':
                print("\n[GOODBYE] Exiting...")
                break
            elif key == 'p':
                self.pause()
                time.sleep(1)
            elif key == 'r':
                self.reset()
                time.sleep(1)
            elif key == 's':
                self.set_time()
                time.sleep(2)
            elif key == ' ':
                if not self.is_running:
                    self.start()
                else:
                    self.pause()
                time.sleep(0.1)

def main():
    """主函数"""
    timer = PomodoroTimer()

    print("\n[POMODORO TIMER] Instructions:")
    print("- [SPACE] - Start timer")
    print("- [P]     - Pause/Resume")
    print("- [R]     - Reset timer")
    print("- [S]     - Change settings")
    print("- [Q]     - Quit")
    print("\nPress Enter to start...")

    # 处理输入错误
    try:
        input()
    except (EOFError, KeyboardInterrupt):
        print("\n[EXIT] Program aborted")
        sys.exit(0)

    timer.run()

if __name__ == "__main__":
    main()