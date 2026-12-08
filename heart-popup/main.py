#!/usr/bin/env python3
"""
暖心爱心弹窗便签 (Heart Popup Sticky Notes)

基于 Python 标准库 Tkinter 的桌面浪漫/暖心祝福弹窗动画：
  1. 第一阶段：按经典心形参数方程依次弹出彩色便签，在屏幕中央汇聚成完整爱心；
  2. 第二阶段：爱心消散后化作满屏随机暖心便签，停留展示；
  3. 第三阶段：所有便签在 1 秒内丝滑退场并自动干净退出进程。

快捷键：动画任意时刻按下【空格键 (Space)】或【Esc 键】均可立即关闭所有窗口并退出。
"""

from __future__ import annotations

import argparse
import math
import random
import signal
import sys
import time
import tkinter as tk

import config


def enable_windows_hidpi() -> None:
    """在 Windows 高分屏下开启 DPI 感知，防止字体与弹窗边缘模糊。"""
    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


def detect_cjk_font() -> str:
    """根据当前操作系统自动匹配清晰美观的默认中文字体。"""
    if sys.platform == "darwin":
        return "PingFang SC"
    if sys.platform == "win32":
        return "Microsoft YaHei"
    return "Sans"


def generate_heart_points(
    count: int,
    screen_width: int,
    screen_height: int,
    win_width: int = config.WINDOW_WIDTH,
    win_height: int = config.WINDOW_HEIGHT,
    base_scale: float = config.HEART_SCALE,
) -> list[tuple[int, int]]:
    """
    根据经典心形参数方程生成屏幕居中的弹窗左上角坐标列表：
        x(θ) = 16 * sin³(θ)
        y(θ) = 13 * cos(θ) - 5 * cos(2θ) - 2 * cos(3θ) - cos(4θ)
    """
    if count <= 0:
        return []

    # 自适应屏幕尺寸，避免小分辨率屏幕下心形边缘被截断
    max_scale_x = max(8.0, (screen_width - win_width - 40) / 32.0)
    max_scale_y = max(8.0, (screen_height - win_height - 80) / 30.0)
    scale = min(base_scale, max_scale_x, max_scale_y)

    # 参数方程 y 的极值范围约为 [-17.0, 11.9]，几何中心在 y ≈ -2.55，做居中补偿
    y_center_offset = -2.55

    max_x = max(0, screen_width - win_width)
    max_y = max(0, screen_height - win_height)

    points: list[tuple[int, int]] = []
    for i in range(count):
        theta = (i / count) * 2.0 * math.pi
        x = 16.0 * (math.sin(theta) ** 3)
        y = (
            13.0 * math.cos(theta)
            - 5.0 * math.cos(2.0 * theta)
            - 2.0 * math.cos(3.0 * theta)
            - math.cos(4.0 * theta)
        )
        sx = int(screen_width / 2.0 + x * scale - win_width / 2.0)
        sy = int(screen_height / 2.0 - (y - y_center_offset) * scale - win_height / 2.0)
        points.append((max(0, min(sx, max_x)), max(0, min(sy, max_y))))

    return points


class HeartPopupApp:
    """基于 Tkinter 事件循环 (after) 的非阻塞弹窗动画控制器。"""

    def __init__(
        self,
        heart_points_count: int = config.HEART_POINTS,
        fullscreen_count: int | None = None,
        stay_seconds: float = config.FULLSCREEN_HOLD_SECONDS,
        heart_only: bool = False,
    ) -> None:
        self.root = tk.Tk()
        self.root.withdraw()

        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()
        self.font_family = detect_cjk_font()

        self.heart_points_count = heart_points_count
        self.heart_only = heart_only
        self.stay_seconds = max(0.5, stay_seconds)

        if fullscreen_count is not None:
            self.fullscreen_total = max(0, fullscreen_count)
        else:
            self.fullscreen_total = (
                (self.screen_w // config.WINDOW_WIDTH) * (self.screen_h // 40)
                + config.FULLSCREEN_EXTRA_COUNT
            )

        self.heart_coords = generate_heart_points(
            count=self.heart_points_count,
            screen_width=self.screen_w,
            screen_height=self.screen_h,
        )

        self.heart_windows: list[tk.Toplevel] = []
        self.fullscreen_windows: list[tk.Toplevel] = []
        self._closing_windows: list[tk.Toplevel] = []
        self._close_start_time: float = 0.0
        self._close_initial_count: int = 0
        self._after_id: str | None = None
        self._exiting: bool = False

        # 全局快捷键绑定：任意阶段按 Space 或 Esc 均可立即退出
        self.root.bind_all("<space>", self._on_exit_shortcut)
        self.root.bind_all("<Escape>", self._on_exit_shortcut)

        # 捕获终端 Ctrl+C 信号，保证优雅清理所有子窗口
        signal.signal(signal.SIGINT, lambda *_: self.force_exit())

    def _schedule(self, delay_ms: int, callback) -> None:
        if not self._exiting:
            self._after_id = self.root.after(max(1, delay_ms), callback)

    def _create_note_window(
        self,
        x: int,
        y: int,
        tip: str | None = None,
        grab_focus: bool = False,
    ) -> tk.Toplevel:
        bg_color = random.choice(config.COLORS)
        text = tip if tip is not None else random.choice(config.TIPS)

        win = tk.Toplevel(self.root)
        win.title(config.WINDOW_TITLE)
        win.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}+{x}+{y}")
        win.resizable(False, False)
        win.attributes("-topmost", True)
        win.configure(bg=bg_color)

        label = tk.Label(
            win,
            text=text,
            bg=bg_color,
            fg=config.TEXT_COLOR,
            font=(self.font_family, config.FONT_SIZE),
            padx=6,
            pady=4,
        )
        label.pack(expand=True, fill="both")

        win.bind("<space>", self._on_exit_shortcut)
        win.bind("<Escape>", self._on_exit_shortcut)

        if grab_focus:
            try:
                win.focus_force()
            except tk.TclError:
                pass

        return win

    @staticmethod
    def _safe_destroy(win: tk.Toplevel) -> None:
        try:
            if win.winfo_exists():
                win.destroy()
        except tk.TclError:
            pass

    def _on_exit_shortcut(self, _event: tk.Event | None = None) -> None:
        self.force_exit()

    def force_exit(self) -> None:
        """立即销毁所有弹窗并结束事件循环。"""
        if self._exiting:
            return
        self._exiting = True

        if self._after_id is not None:
            try:
                self.root.after_cancel(self._after_id)
            except tk.TclError:
                pass
            self._after_id = None

        for win in self.heart_windows + self.fullscreen_windows:
            self._safe_destroy(win)

        self.heart_windows.clear()
        self.fullscreen_windows.clear()

        try:
            self.root.quit()
            self.root.destroy()
        except tk.TclError:
            pass

    # ==================== 第一阶段：绘制心形轨迹 ====================

    def _spawn_heart_step(self, index: int = 0) -> None:
        if self._exiting:
            return

        total = len(self.heart_coords)
        if index < total:
            x, y = self.heart_coords[index]
            is_last = index == total - 1
            tip = config.FINALE_TIP if (is_last and config.FINALE_TIP) else None
            win = self._create_note_window(x, y, tip=tip, grab_focus=(index == 0))
            self.heart_windows.append(win)
            self._schedule(config.HEART_INTERVAL_MS, lambda: self._spawn_heart_step(index + 1))
            return

        # 爱心绘制完毕：若开启 --heart-only，则停留展示后直接进入丝滑退场
        if self.heart_only:
            hold_ms = int(self.stay_seconds * 1000)
            self._schedule(hold_ms, lambda: self._start_cascade_close(self.heart_windows))
        else:
            hold_ms = int(config.HEART_HOLD_SECONDS * 1000)
            self._schedule(hold_ms, self._transition_to_fullscreen)

    def _transition_to_fullscreen(self) -> None:
        if self._exiting:
            return

        for win in self.heart_windows:
            self._safe_destroy(win)
        self.heart_windows.clear()

        self._spawn_fullscreen_step(0)

    # ==================== 第二阶段：满屏随机暖心便签 ====================

    def _spawn_fullscreen_step(self, index: int = 0) -> None:
        if self._exiting:
            return

        if index < self.fullscreen_total:
            max_x = max(0, self.screen_w - config.WINDOW_WIDTH)
            max_y = max(0, self.screen_h - config.WINDOW_HEIGHT)
            x = random.randint(0, max_x)
            y = random.randint(0, max_y)
            win = self._create_note_window(x, y, grab_focus=(index == 0))
            self.fullscreen_windows.append(win)
            self._schedule(
                config.FULLSCREEN_INTERVAL_MS,
                lambda: self._spawn_fullscreen_step(index + 1),
            )
            return

        hold_ms = int(self.stay_seconds * 1000)
        self._schedule(hold_ms, lambda: self._start_cascade_close(self.fullscreen_windows))

    # ==================== 第三阶段：按时间轴丝滑退场 ====================

    def _start_cascade_close(self, windows: list[tk.Toplevel]) -> None:
        if self._exiting:
            return

        self._closing_windows = list(windows)
        self._close_initial_count = len(self._closing_windows)
        if self._close_initial_count == 0:
            self.force_exit()
            return

        self._close_start_time = time.perf_counter()
        self._cascade_close_tick()

    def _cascade_close_tick(self) -> None:
        if self._exiting:
            return

        duration = max(0.05, config.CLOSE_DURATION_SECONDS)
        elapsed = time.perf_counter() - self._close_start_time
        progress = min(1.0, elapsed / duration)

        target_closed = int(round(progress * self._close_initial_count))
        already_closed = self._close_initial_count - len(self._closing_windows)
        to_close_now = max(1, target_closed - already_closed) if progress >= 1.0 else (target_closed - already_closed)

        for _ in range(min(to_close_now, len(self._closing_windows))):
            win = self._closing_windows.pop(0)
            self._safe_destroy(win)

        if not self._closing_windows or progress >= 1.0:
            for win in self._closing_windows:
                self._safe_destroy(win)
            self._closing_windows.clear()
            self.force_exit()
            return

        # 约 60fps 刷新退场动画，不受系统单次定时器精度拖慢总时长
        self._schedule(16, self._cascade_close_tick)

    def run(self) -> None:
        """启动弹窗动画事件循环。"""
        self._schedule(10, lambda: self._spawn_heart_step(0))
        self.root.mainloop()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="暖心爱心弹窗便签 —— 基于 Tkinter 的心形轨迹与满屏祝福桌面动画"
    )
    parser.add_argument(
        "--points",
        type=int,
        default=config.HEART_POINTS,
        help=f"第一阶段组成爱心的弹窗数量（默认: {config.HEART_POINTS}）",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=None,
        help="第二阶段满屏便签数量（默认按屏幕分辨率自动计算）",
    )
    parser.add_argument(
        "--stay",
        type=float,
        default=config.FULLSCREEN_HOLD_SECONDS,
        help=f"满屏停留展示秒数（默认: {config.FULLSCREEN_HOLD_SECONDS}）",
    )
    parser.add_argument(
        "--heart-only",
        action="store_true",
        help="仅展示第一阶段爱心轨迹弹窗，跳过满屏随机弹窗阶段",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="无界面校验心形坐标计算与配置参数（用于测试或 CI 环境）",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.dry_run:
        sample_points = generate_heart_points(args.points, 1920, 1080)
        print(
            f"[OK] 配置校验通过：共生成 {len(sample_points)} 个心形坐标点，"
            f"预设文案 {len(config.TIPS)} 条，配色 {len(config.COLORS)} 种。"
        )
        return

    enable_windows_hidpi()
    app = HeartPopupApp(
        heart_points_count=args.points,
        fullscreen_count=args.count,
        stay_seconds=args.stay,
        heart_only=args.heart_only,
    )
    app.run()


if __name__ == "__main__":
    main()
