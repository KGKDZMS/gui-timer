import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading

class PomodoroTimer:
    def __init__(self, root):
        self.root = root
        self.root.title("番茄钟 - Pomodoro Timer")
        self.root.geometry("450x600")
        self.root.resizable(False, False)

        # 设置渐变背景
        self.setup_gradient_background()

        # 计时器变量
        self.work_minutes = 25
        self.break_minutes = 5
        self.current_time = 0
        self.is_running = False
        self.is_work_mode = True
        self.timer_thread = None
        self.completed_pomodoros = 0

        # 设置字体（使用系统默认字体）
        self.title_font = ('Arial', 24, 'bold')
        self.mode_font = ('Arial', 16)
        self.time_font = ('Arial', 48, 'bold')
        self.button_font = ('Arial', 12, 'bold')
        self.text_font = ('Arial', 11)

        # 创建界面
        self.setup_ui()

        # 更新显示
        self.update_display()

    def setup_gradient_background(self):
        """设置渐变背景"""
        # 创建canvas作为背景
        self.canvas = tk.Canvas(self.root, width=450, height=600, highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)

        # 创建渐变色
        self.draw_gradient()

    def draw_gradient(self):
        """绘制渐变背景"""
        width = 450
        height = 600

        # 使用截图中的配色
        colors = [
            "#FF8787",  # 浅红色
            "#FF6B6B",  # 中红色
            "#FF5252",  # 红色
            "#FF4757",  # 深红色
            "#EE5A24",  # 橙红色
            "#FF6348"   # 番茄色
        ]

        # 绘制渐变
        for i in range(height):
            # 计算当前行的颜色
            ratio = i / height
            color_index = int(ratio * (len(colors) - 1))
            local_ratio = (ratio * (len(colors) - 1)) % 1

            if color_index < len(colors) - 1:
                # 插值颜色
                color1 = colors[color_index]
                color2 = colors[color_index + 1]

                # 简单的颜色混合
                r1, g1, b1 = int(color1[1:3], 16), int(color1[3:5], 16), int(color1[5:7], 16)
                r2, g2, b2 = int(color2[1:3], 16), int(color2[3:5], 16), int(color2[5:7], 16)

                r = int(r1 + (r2 - r1) * local_ratio)
                g = int(g1 + (g2 - g1) * local_ratio)
                b = int(b1 + (b2 - b1) * local_ratio)

                color = f"#{r:02x}{g:02x}{b:02x}"
            else:
                color = colors[-1]

            self.canvas.create_line(0, i, width, i, fill=color, width=1)

    def setup_ui(self):
        """设置用户界面"""
        # 创建主框架
        main_frame = tk.Frame(self.root, bg='white', highlightthickness=0)
        main_frame.place(relx=0.5, rely=0.5, anchor='center')
        main_frame.config(width=380, height=570)
        main_frame.pack_propagate(False)

        # 番茄图标
        tomato_frame = tk.Frame(main_frame, bg='white', height=80)
        tomato_frame.pack(fill='x', pady=(30, 10))
        tomato_frame.pack_propagate(False)

        # 使用emoji作为番茄图标
        tomato_label = tk.Label(tomato_frame, text="🍅",
                               font=('Arial', 60), bg='white')
        tomato_label.pack()

        # 标题
        title_label = tk.Label(main_frame, text="番茄钟",
                              font=self.title_font,
                              bg='white', fg='#FF6B6B')
        title_label.pack(pady=(0, 10))

        # 模式标签
        self.mode_label = tk.Label(main_frame, text="工作时间",
                                  font=self.mode_font,
                                  bg='white', fg='#333')
        self.mode_label.pack(pady=5)

        # 时间显示
        self.time_label = tk.Label(main_frame, text="25:00",
                                  font=self.time_font,
                                  bg='white', fg='#FF6B6B')
        self.time_label.pack(pady=20)

        # 进度条
        progress_frame = tk.Frame(main_frame, bg='white')
        progress_frame.pack(fill='x', padx=40, pady=10)

        tk.Label(progress_frame, text="进度",
                font=self.text_font, bg='white').pack()

        self.progress = ttk.Progressbar(progress_frame, length=300,
                                       mode='determinate',
                                       style='Custom.Horizontal.TProgressbar')
        self.progress.pack(pady=10)

        # 自定义进度条样式
        style = ttk.Style()
        style.theme_use('default')
        style.configure('Custom.Horizontal.TProgressbar',
                      background='#FF6B6B',
                      troughcolor='#f0f0f0',
                      borderwidth=0,
                      lightcolor=None,
                      darkcolor=None)

        # 按钮框架
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(pady=20)

        # 开始/暂停按钮
        self.start_button = tk.Button(button_frame, text="开始",
                                     command=self.toggle_timer,
                                     font=self.button_font,
                                     bg='#51CF66', fg='white',
                                     width=10, height=2,
                                     relief='flat',
                                     cursor='hand2')
        self.start_button.grid(row=0, column=0, padx=10, pady=5)

        # 重置按钮
        self.reset_button = tk.Button(button_frame, text="重置",
                                     command=self.reset_timer,
                                     font=self.button_font,
                                     bg='#FF8787', fg='white',
                                     width=10, height=2,
                                     relief='flat',
                                     cursor='hand2')
        self.reset_button.grid(row=0, column=1, padx=10, pady=5)

        # 设置按钮
        self.settings_button = tk.Button(button_frame, text="设置",
                                        command=self.open_settings,
                                        font=self.button_font,
                                        bg='#4ECDC4', fg='white',
                                        width=10, height=2,
                                        relief='flat',
                                        cursor='hand2')
        self.settings_button.grid(row=1, column=0, columnspan=2, pady=10)

        # 统计信息
        stats_frame = tk.Frame(main_frame, bg='white')
        stats_frame.pack(pady=10)

        self.stats_label = tk.Label(stats_frame,
                                   text=f"已完成番茄钟: {self.completed_pomodoros}",
                                   font=self.text_font,
                                   bg='white', fg='#666')
        self.stats_label.pack()

        # 当前时间设置显示
        self.settings_display = tk.Label(stats_frame,
                                       text=f"工作: {self.work_minutes}分钟 | 休息: {self.break_minutes}分钟",
                                       font=self.text_font,
                                       bg='white', fg='#888')
        self.settings_display.pack()

    def open_settings(self):
        """打开设置窗口"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("时间设置")
        settings_window.geometry("300x250")
        settings_window.resizable(False, False)
        settings_window.configure(bg='white')

        # 设置窗口居中
        settings_window.transient(self.root)
        settings_window.grab_set()

        # 标题
        title_label = tk.Label(settings_window, text="设置时间",
                              font=self.title_font,
                              bg='white', fg='#FF6B6B')
        title_label.pack(pady=20)

        # 工作时间设置
        work_frame = tk.Frame(settings_window, bg='white')
        work_frame.pack(pady=10, padx=20, fill='x')

        tk.Label(work_frame, text="工作时间（分钟）：",
                font=self.text_font, bg='white').pack(side='left')

        work_var = tk.StringVar(value=str(self.work_minutes))
        work_entry = tk.Entry(work_frame, textvariable=work_var,
                             font=self.text_font, width=10,
                             justify='center')
        work_entry.pack(side='right')

        # 休息时间设置
        break_frame = tk.Frame(settings_window, bg='white')
        break_frame.pack(pady=10, padx=20, fill='x')

        tk.Label(break_frame, text="休息时间（分钟）：",
                font=self.text_font, bg='white').pack(side='left')

        break_var = tk.StringVar(value=str(self.break_minutes))
        break_entry = tk.Entry(break_frame, textvariable=break_var,
                              font=self.text_font, width=10,
                              justify='center')
        break_entry.pack(side='right')

        # 保存按钮
        save_button = tk.Button(settings_window, text="保存设置",
                               command=lambda: self.save_settings(work_var, break_var, settings_window),
                               font=self.button_font,
                               bg='#51CF66', fg='white',
                               width=15, height=2,
                               relief='flat')
        save_button.pack(pady=20)

    def save_settings(self, work_var, break_var, window):
        """保存设置"""
        try:
            work_time = int(work_var.get())
            break_time = int(break_var.get())

            if work_time > 0 and break_time > 0:
                self.work_minutes = work_time
                self.break_minutes = break_time

                # 如果不在运行中，重置时间
                if not self.is_running:
                    self.current_time = work_time * 60

                # 更新显示
                self.update_display()
                self.settings_display.config(text=f"工作: {self.work_minutes}分钟 | 休息: {self.break_minutes}分钟")

                window.destroy()
                messagebox.showinfo("成功", "设置已保存！")
            else:
                messagebox.showerror("错误", "时间必须大于0！")
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字！")

    def update_display(self):
        """更新时间显示"""
        minutes = self.current_time // 60
        seconds = self.current_time % 60
        time_str = f"{minutes:02d}:{seconds:02d}"
        self.time_label.config(text=time_str)

        # 更新进度条
        if self.is_work_mode:
            total_seconds = self.work_minutes * 60
        else:
            total_seconds = self.break_minutes * 60

        if total_seconds > 0:
            progress_value = ((total_seconds - self.current_time) / total_seconds) * 100
            self.progress['value'] = progress_value

        # 更新模式
        mode_text = "工作时间" if self.is_work_mode else "休息时间"
        self.mode_label.config(text=mode_text)

        # 更新统计
        self.stats_label.config(text=f"已完成番茄钟: {self.completed_pomodoros}")

        # 继续更新
        if self.is_running:
            self.root.after(100, self.update_display)

    def toggle_timer(self):
        """切换计时器状态"""
        if self.is_running:
            self.pause_timer()
        else:
            self.start_timer()

    def start_timer(self):
        """开始计时"""
        if not self.is_running:
            # 如果时间被用完了，重置到当前模式的时间
            if self.current_time == 0:
                if self.is_work_mode:
                    self.current_time = self.work_minutes * 60
                else:
                    self.current_time = self.break_minutes * 60

            self.is_running = True
            self.timer_thread = threading.Thread(target=self.countdown)
            self.timer_thread.daemon = True
            self.timer_thread.start()
            self.update_display()
            # 更新按钮样式
            self.start_button.config(bg='#FFB84D')

    def pause_timer(self):
        """暂停计时"""
        self.is_running = False
        # 更新按钮样式
        self.start_button.config(bg='#51CF66')

    def reset_timer(self):
        """重置计时器"""
        self.is_running = False
        self.is_work_mode = True
        self.current_time = self.work_minutes * 60
        self.update_display()
        self.start_button.config(bg='#51CF66')
        print("Timer reset")

    def countdown(self):
        """倒计时"""
        while self.is_running and self.current_time > 0:
            time.sleep(1)
            self.current_time -= 1
            self.root.after(0, self.update_display)

        if self.current_time == 0 and self.is_running:
            self.timer_finished()

    def timer_finished(self):
        """计时结束"""
        self.is_running = False
        self.root.bell()

        if self.is_work_mode:
            messagebox.showinfo("完成！", "工作时间结束！该休息一下了！")
            self.completed_pomodoros += 1
            self.is_work_mode = False
            self.current_time = self.break_minutes * 60
        else:
            messagebox.showinfo("完成！", "休息时间结束！继续工作吧！")
            self.is_work_mode = True
            self.current_time = self.work_minutes * 60

        self.start_button.config(bg='#51CF66')
        self.update_display()

def main():
    """主函数"""
    root = tk.Tk()

    # 设置窗口属性
    root.configure(bg='white')

    app = PomodoroTimer(root)

    # 运行主循环
    root.mainloop()

if __name__ == "__main__":
    main()