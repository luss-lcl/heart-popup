# 暖心爱心弹窗便签 · Heart Popup Notes

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/Dependencies-Zero%20(Stdlib%20Tkinter)-success" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-informational" alt="Cross Platform">
  <img src="https://img.shields.io/badge/License-MIT-pink" alt="MIT License">
</p>

一个**零第三方依赖**（纯 Python 标准库 `tkinter` 实现）的桌面浪漫/暖心便签弹窗动画。启动后会在屏幕中央按心形轨迹依次弹出彩色祝福便签，汇聚成完整爱心后化作满屏温暖提示，最后丝滑退场并自动干净退出。

<p align="center">
  <img src="assets/preview.gif" alt="Heart Popup 动态效果预览" width="100%">
</p>

> 🌐 **在线交互网页体验版**：本仓库同时在 [`docs/index.html`](docs/index.html) 内置了零依赖网页复刻版。在 GitHub 仓库进入 **Settings → Pages → Build and deployment**，选择分支 `main`、目录 `/docs` 并保存，即可获得手机/电脑浏览器直连的动态预览网址（如 `https://luss-lcl.github.io/heart-popup/`）。

---

## ✨ 特性亮点

- **零依赖开箱即用**：仅使用 Python 内置标准库（`tkinter`、`math`、`random`），无需 `pip install` 任何第三方包。
- **三段式丝滑编排**：
  1. **心形汇聚**：按经典心形参数方程依次弹出 100 张马卡龙色便签，收尾定格专属文案；
  2. **满屏暖意**：爱心停留后化作满屏随机暖心提示，根据屏幕分辨率自动适配密度；
  3. **帧同步退场**：基于真实时间轴在 `1.0s` 内平滑收起所有窗口，自动退出无后台残留进程。
- **非阻塞随时退出**：基于 Tkinter `after` 事件循环构建，动画任意阶段按下 **`Space`（空格键）** 或 **`Esc` 键** 即可毫秒级关闭全部窗口，绝不卡死桌面。
- **跨平台高清适配**：自动开启 Windows 高分屏 HiDPI 清晰渲染，自动匹配 Windows（微软雅黑）/ macOS（苹方）/ Linux 中文字体，并兼容系统深色模式。
- **配置与逻辑分离**：所有祝福文案、配色与时间节奏均集中在 [`config.py`](config.py)，改字不改代码。

---

## 📐 心形数学原理

第一阶段弹窗坐标由经典参数心形线方程生成（$\theta \in [0, 2\pi)$）：

$$
\begin{cases}
x(\theta) = 16 \sin^3(\theta) \\
y(\theta) = 13 \cos(\theta) - 5 \cos(2\theta) - 2 \cos(3\theta) - \cos(4\theta)
\end{cases}
$$

程序会根据当前屏幕宽高自动计算居中偏移与安全缩放比例，确保在小尺寸笔记本与大屏显示器上都能呈现完整对称的爱心轮廓。

---

## 🚀 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/luss-lcl/heart-popup.git
cd heart-popup
```

### 2. 直接运行

- **Windows**：
  ```bash
  python main.py
  ```
- **macOS / Linux**：
  ```bash
  python3 main.py
  ```

> 💡 **退出快捷键**：动画播放期间，随时按键盘 **`空格键 (Space)`** 或 **`Esc`** 即可立刻关闭所有弹窗并退出程序。
>
> *(注：极少数精简版 Linux 或 Homebrew Python 若提示 `No module named '_tkinter'`，可执行 `sudo apt install python3-tk` 或 `brew install python-tk` 补齐标准库组件。)*

---

## 🎨 自定义你的专属文案与配色

只需用任意文本编辑器打开 [`config.py`](config.py) 即可自由定制：

```python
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

# 便签背景色池（支持英文颜色名或 "#FFB6C1" 等十六进制色值）
COLORS: list[str] = [
    "pink",
    "lightblue",
    "lightgreen",
    "lemonchiffon",
    "hotpink",
    "skyblue",
]
```

---

## ⚙️ 命令行参数（可选）

除了直接运行 `python main.py` 外，还支持通过命令行参数灵活预览不同效果：

| 参数 | 说明 | 示例 |
| :--- | :--- | :--- |
| `--heart-only` | 仅展示第一阶段爱心轨迹动画，跳过满屏随机弹窗 | `python main.py --heart-only` |
| `--points N` | 自定义组成爱心的弹窗数量（默认 `100`） | `python main.py --points 120` |
| `--count N` | 自定义第二阶段满屏弹窗数量（默认随分辨率自适应） | `python main.py --count 150` |
| `--stay SEC` | 自定义停留展示秒数（默认 `10.0` 秒） | `python main.py --stay 5` |
| `--dry-run` | 无界面校验坐标计算与配置（适用于服务器/CI 测试） | `python main.py --dry-run` |

---

## 📦 打包成独立可执行程序发给朋友（无需对方安装 Python）

如果你想把改好文案的程序发给没有安装 Python 的朋友双击运行，可以使用 `PyInstaller` 一键打包：

```bash
# 1. 安装打包工具
pip install pyinstaller

# 2. 打包为无黑框单文件程序（Windows 生成 .exe，macOS 生成 .app）
pyinstaller --noconsole --onefile --name "温馨提示" main.py
```

打包完成后，在生成的 `dist/` 文件夹中即可找到独立的 **`温馨提示.exe`**（Windows）或 **`温馨提示.app`**（macOS），直接发送给对方双击即可运行。

---

## 📁 项目结构

```text
heart-popup/
├── .github/workflows/
│   └── ci.yml           # GitHub Actions 跨平台语法与坐标自动校验
├── assets/
│   └── preview.gif      # 真实三阶段动态 GIF 效果预览图（全平台 GitHub 兼容）
├── docs/
│   ├── .nojekyll        # GitHub Pages 静态托管标记
│   └── index.html       # 浏览器在线交互动态预览网页（支持拖拽便签与模式切换）
├── config.py            # 文案、配色、窗口尺寸与动画节奏配置
├── main.py              # 主程序入口（非阻塞事件循环 + CLI 参数支持）
├── requirements.txt     # 依赖说明（运行时零第三方依赖）
├── .gitignore           # Git 忽略规则
├── LICENSE              # MIT 开源许可证
└── README.md            # 项目说明文档
```

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源，欢迎自由修改、分享与二创。
