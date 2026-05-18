#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 1: Hello PyQt6 — 第一个窗口
================================
学习目标:
  1. 理解 QApplication 和事件循环
  2. 创建第一个 QMainWindow
  3. 了解 PyQt6 应用的基本结构
  4. 熟悉窗口属性设置（标题、大小、位置）

参考:
  https://www.riverbankcomputing.com/static/Docs/PyQt6/introduction.html
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtwidgets/qapplication.html
"""

import sys

# ============================================================================
# PyQt6 核心模块导入
# ============================================================================
# QtWidgets: 包含所有 UI 控件类（窗口、按钮、布局等）
#   - QApplication: 管理 GUI 程序的控制流和主要设置
#   - QMainWindow: 带菜单栏、工具栏、状态栏的主窗口框架
#   - QLabel: 文本/图片显示控件
#   - QWidget: 所有 UI 控件的基类
# QtCore: 核心非 GUI 功能（信号/槽、事件循环、定时器等）
#   - Qt: 包含各种枚举常量（对齐方式、窗口标志等）
# QtGui: GUI 相关功能（字体、颜色、图标等）
#   - QFont: 字体对象
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel, QWidget, QVBoxLayout
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


# ============================================================================
# 方式一：最简单的 PyQt6 应用（4 行代码）
# ============================================================================
def simplest_app():
    """最小化的 PyQt6 应用示例 — 了解骨架即可，注释掉不运行。"""
    # 这段代码展示了 PyQt6 应用的最简结构，实际运行会一闪而过
    app = QApplication(sys.argv)   # 1. 创建 QApplication（必须有且仅有一个）
    window = QWidget()              # 2. 创建窗口
    window.show()                   # 3. 显示窗口
    sys.exit(app.exec())           # 4. 进入事件循环，程序退出时返回状态码


# ============================================================================
# 方式二：带中心的 QMainWindow（推荐写法）
# ============================================================================
class MainWindow(QMainWindow):
    """
    继承 QMainWindow 的自定义主窗口。

    QMainWindow vs QWidget:
      - QMainWindow 自带菜单栏(QMenuBar)、工具栏(QToolBar)、状态栏(QStatusBar)、
        中心部件(central widget)、可停靠部件(QDockWidget) 五大布局区域。
      - QWidget 只是一个空的矩形区域，适合作为子部件或简单窗口。

    窗口生命周期:
      __init__() → show() → 事件循环 → closeEvent() → 析构
    """

    def __init__(self):
        # super().__init__() 调用 QMainWindow 的构造函数
        # 这一步创建了底层的 C++ QMainWindow 对象
        super().__init__()

        # ------------------------------------------------------------------
        # 设置窗口属性
        # ------------------------------------------------------------------
        # setWindowTitle: 设置窗口标题栏文字
        self.setWindowTitle("Unit 1: Hello PyQt6")

        # resize(width, height): 设置窗口初始大小（像素）
        # 用户仍可手动调整窗口大小
        self.resize(600, 400)

        # setMinimumSize: 设置窗口最小尺寸，防止缩得太小导致布局崩溃
        self.setMinimumSize(300, 200)

        # ------------------------------------------------------------------
        # 创建中心部件
        # ------------------------------------------------------------------
        # QMainWindow 需要一个 central widget 来承载内容
        # 这里用 QWidget + QVBoxLayout 的组合来放置子控件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # QVBoxLayout: 垂直布局，子控件从上到下排列
        # 常见布局还有 QHBoxLayout（水平）、QGridLayout（网格）
        layout = QVBoxLayout(central_widget)

        # ------------------------------------------------------------------
        # 创建标签控件
        # ------------------------------------------------------------------
        # QLabel: 显示文本或图片的控件
        #   - 支持纯文本、富文本(HTML)、图片
        #   - 可以通过 setAlignment 设置对齐方式
        label = QLabel("欢迎来到 PyQt6 的世界！\n\n这是你的第一个 PyQt6 窗口。")

        # Qt.AlignmentFlag.AlignCenter: 文本水平和垂直居中
        # PyQt6 使用 Python 标准 Enum，不能用 int 代替
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 设置字体：字体族 "Menlo"（macOS 等宽字体），大小 18
        # 跨平台建议用通用字体族名（如 "sans-serif"），或用 QFontDatabase 查询可用字体
        font = QFont("Menlo", 18)
        label.setFont(font)

        # ------------------------------------------------------------------
        # 创建版本信息标签
        # ------------------------------------------------------------------
        info = QLabel(
            f"Python: {sys.version.split()[0]}\n"
            f"PyQt6: 学习中..."
        )
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setStyleSheet("color: gray;")  # QSS 设置文字颜色

        # ------------------------------------------------------------------
        # 将控件添加到布局
        # ------------------------------------------------------------------
        # addWidget: 按添加顺序排列
        # addStretch(): 添加弹性空间（弹簧），在控件之间填充空白
        layout.addStretch()     # 顶部弹性空间
        layout.addWidget(label)  # 主标签
        layout.addSpacing(20)    # 固定 20px 间距
        layout.addWidget(info)   # 版本信息
        layout.addStretch()     # 底部弹性空间


# ============================================================================
# 程序入口
# ============================================================================
if __name__ == "__main__":
    # ------------------------------------------------------------------
    # QApplication 是 PyQt6 应用的"发动机"
    # ------------------------------------------------------------------
    # sys.argv: 传递给 Qt 的命令行参数（如 --style fusion 切换主题）
    # 每个 PyQt6 应用 有且仅有一个 QApplication 实例
    # 必须在创建任何 widget 之前创建
    app = QApplication(sys.argv)

    # 可选：设置应用级别的属性
    app.setApplicationName("PyQt6 学习计划")
    app.setOrganizationName("PyQt6 Learner")

    # ------------------------------------------------------------------
    # 创建并显示主窗口
    # ------------------------------------------------------------------
    # show() 是 QWidget 的方法，让窗口可见
    # 如果不用 show()，窗口存在但不可见
    window = MainWindow()
    window.show()

    # ------------------------------------------------------------------
    # app.exec() — 进入事件循环
    # ------------------------------------------------------------------
    # 这是整个 GUI 程序的核心：
    #   - 启动 Qt 事件循环（event loop）
    #   - 循环处理鼠标点击、键盘输入、窗口重绘、定时器等事件
    #   - 直到最后一个窗口关闭，返回退出状态码
    # sys.exit() 确保程序以正确的状态码退出
    sys.exit(app.exec())

# ============================================================================
# 关键知识点总结：
# ============================================================================
# 1. QApplication(sys.argv) — PyQt6 应用的起点，管理事件循环
# 2. QMainWindow — 标准主窗口，有菜单栏/工具栏/状态栏
# 3. 布局管理器（QVBoxLayout 等）— 自动排列控件，响应窗口缩放
# 4. app.exec() — 进入事件循环，阻塞直到退出
# 5. 每个 widget 必须 show() 才能可见
# 6. PyQt6 枚举是 Python Enum，不能用整数代替
