"""
暖心爱心弹窗便签 - 配置文件 (Configuration)

修改本文件即可自定义弹窗文案、背景配色、窗口尺寸与动画时间参数，无需改动主程序逻辑。
"""

from __future__ import annotations

# ==================== 文案配置 ====================

# 弹窗标题栏文字
WINDOW_TITLE: str = "温馨提示"

# 随机轮播的暖心提示语（可自由增删改）
TIPS: list[str] = [
    "多喝水",
    "好好爱自己",
    "好好吃饭",
    "保持好心情",
    "我想你了",
    "顺顺利利",
    "别熬夜",
    "天凉了多穿衣服",
]

# 爱心轨迹最后一个弹窗的专属收尾文案（设为 None 则同样随机抽取 TIPS）
FINALE_TIP: str | None = "充实自己"


# ==================== 外观与配色 ====================

# 便签背景色池（支持标准颜色名或十六进制色值，如 "#FFB6C1"）
COLORS: list[str] = [
    "pink",
    "lightblue",
    "lightgreen",
    "lemonchiffon",
    "hotpink",
    "skyblue",
]

# 文字颜色（显式指定深色，避免 macOS / Linux 深色模式下默认白色文字看不清）
TEXT_COLOR: str = "#222222"

# 单个弹窗尺寸（像素）
WINDOW_WIDTH: int = 150
WINDOW_HEIGHT: int = 60

# 字号大小
FONT_SIZE: int = 14


# ==================== 动画节奏配置 ====================

# 第一阶段：爱心轨迹弹窗数量
HEART_POINTS: int = 100

# 爱心基础缩放系数（屏幕较小时会自动按比例微调以防超出屏幕边缘）
HEART_SCALE: float = 20.0

# 爱心阶段每个弹窗出现的间隔（毫秒）
HEART_INTERVAL_MS: int = 30

# 完整爱心成型后的停留展示时间（秒）
HEART_HOLD_SECONDS: float = 1.0

# 第二阶段：满屏随机便签每个弹窗出现的间隔（毫秒）
FULLSCREEN_INTERVAL_MS: int = 5

# 满屏便签额外叠加数量（总数量 = 屏幕网格密度估算值 + EXTRA）
FULLSCREEN_EXTRA_COUNT: int = 50

# 满屏便签成型后的停留展示时间（秒）
FULLSCREEN_HOLD_SECONDS: float = 10.0

# 第三阶段：所有弹窗丝滑退场的总耗时（秒）
CLOSE_DURATION_SECONDS: float = 1.0
