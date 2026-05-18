#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 3: 信号与槽（Signals & Slots）
================================
学习目标:
  1. 理解 Qt 信号/槽通信机制
  2. 连接内置信号到 Python 函数/方法
  3. 使用 pyqtSignal 定义自定义信号
  4. 掌握信号参数传递
  5. 了解 disconnect 和信号重载

参考:
  https://www.riverbankcomputing.com/static/Docs/PyQt6/signals_slots.html
"""

import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QSlider, QProgressBar,
    QGroupBox, QSpinBox,
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject


# ============================================================================
# 自定义工件类：使用 pyqtSignal 定义信号
# ============================================================================
class Counter(QObject):
    """
    一个简单的计数器类，展示自定义信号的用法。

    为什么继承 QObject？
      - 只有 QObject 子类才能定义 pyqtSignal
      - QObject 提供信号/槽基础设施

    pyqtSignal 语法:
      pyqtSignal()             — 无参数信号
      pyqtSignal(int)          — 带一个 int 参数的信号
      pyqtSignal(int, str)     — 带多个参数的信号
      pyqtSignal([int], [str]) — 重载信号（两种签名）
    """

    # 定义两个信号
    # value_changed: 计数变化时发射，携带新值
    value_changed = pyqtSignal(int)
    # threshold_reached: 达到阈值时发射，携带消息
    threshold_reached = pyqtSignal(str)

    def __init__(self, threshold=10):
        super().__init__()
        self._value = 0
        self._threshold = threshold

    def increment(self):
        """计数+1，发射 value_changed 信号"""
        self._value += 1
        # emit() 发射信号，参数类型与定义时一致
        self.value_changed.emit(self._value)

        if self._value >= self._threshold:
            msg = f"已达阈值 {self._threshold}！当前值: {self._value}"
            self.threshold_reached.emit(msg)

    def decrement(self):
        """计数-1（不低于0）"""
        if self._value > 0:
            self._value -= 1
            self.value_changed.emit(self._value)

    def reset(self):
        """重置计数"""
        self._value = 0
        self.value_changed.emit(self._value)

    @property
    def value(self):
        return self._value


# ============================================================================
# 主窗口
# ============================================================================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 3: 信号与槽")
        self.resize(650, 550)
        self.setMinimumSize(450, 400)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # ------------------------------------------------------------------
        # 区域 1: 基础信号/槽 — 按钮点击
        # ------------------------------------------------------------------
        layout.addWidget(self._build_basic_signal_slot())

        # ------------------------------------------------------------------
        # 区域 2: 自定义信号 — 计数器
        # ------------------------------------------------------------------
        layout.addWidget(self._build_custom_signal())

        # ------------------------------------------------------------------
        # 区域 3: 信号携带参数 — 滑块联动
        # ------------------------------------------------------------------
        layout.addWidget(self._build_signal_with_args())

        layout.addStretch()

    # ======================================================================
    # 区域 1: 基础信号/槽
    # ======================================================================
    def _build_basic_signal_slot(self):
        """
        内置信号示例:
          QPushButton.clicked(bool)
          QLineEdit.textChanged(str)
          QTextEdit.textChanged()

        连接方式:
          signal.connect(slot)
            slot 可以是普通函数、lambda、绑定方法
        """
        group = QGroupBox("区域1: 基础信号与槽")
        vbox = QVBoxLayout()

        # --- 按钮点击 ---
        btn_click = QPushButton("点击我")
        # 连接 clicked 信号到 on_button_clicked 方法
        # clicked 信号自带一个 bool 参数（checked），可以不接收
        btn_click.clicked.connect(self.on_button_clicked)
        vbox.addWidget(btn_click)

        self.click_label = QLabel("等待点击...")
        vbox.addWidget(self.click_label)

        # --- 输入框文本变化 ---
        self.input_line = QLineEdit()
        self.input_line.setPlaceholderText("输入文字，实时显示在下方...")
        # textChanged(str) — 每次文本变化都发射
        self.input_line.textChanged.connect(self.on_text_changed)
        vbox.addWidget(self.input_line)

        self.text_mirror = QLabel("（未输入）")
        self.text_mirror.setStyleSheet("color: blue;")
        vbox.addWidget(self.text_mirror)

        # --- 使用 lambda 连接（适合简单操作） ---
        row_hbox = QHBoxLayout()
        for text in ["A", "B", "C"]:
            btn = QPushButton(text)
            # lambda 可以捕获循环变量，但需要用默认参数绑定
            btn.clicked.connect(lambda checked, t=text: self.on_letter_clicked(t))
            row_hbox.addWidget(btn)
        vbox.addLayout(row_hbox)

        group.setLayout(vbox)
        return group

    def on_button_clicked(self, checked=False):
        """按钮点击槽函数。checked 参数来自 clicked(bool)"""
        self.click_label.setText(f"按钮被点击了！（checked={checked}）")

    def on_text_changed(self, text: str):
        """输入框文本变化槽函数"""
        if text:
            self.text_mirror.setText(f"你输入了: {text}")
        else:
            self.text_mirror.setText("（输入为空）")

    def on_letter_clicked(self, letter: str):
        """lambda 连接的字母按钮槽函数"""
        self.click_label.setText(f"你点击了字母: {letter}")

    # ======================================================================
    # 区域 2: 自定义信号
    # ======================================================================
    def _build_custom_signal(self):
        """
        自定义信号示例:
          1. 定义: value_changed = pyqtSignal(int)
          2. 发射: self.value_changed.emit(value)
          3. 连接: obj.value_changed.connect(slot)
        """
        group = QGroupBox("区域2: 自定义信号（计数器）")
        vbox = QVBoxLayout()

        # 创建 Counter 实例
        self.counter = Counter(threshold=5)

        # 连接自定义信号到槽
        self.counter.value_changed.connect(self.on_counter_changed)
        self.counter.threshold_reached.connect(self.on_threshold_reached)

        # 按钮行
        btn_row = QHBoxLayout()
        btn_inc = QPushButton("+1 增加")
        btn_inc.clicked.connect(self.counter.increment)
        btn_row.addWidget(btn_inc)

        btn_dec = QPushButton("-1 减少")
        btn_dec.clicked.connect(self.counter.decrement)
        btn_row.addWidget(btn_dec)

        btn_reset = QPushButton("重置")
        btn_reset.clicked.connect(self.counter.reset)
        btn_row.addWidget(btn_reset)
        vbox.addLayout(btn_row)

        # 显示计数
        self.counter_display = QLabel("计数: 0")
        font = self.counter_display.font()
        font.setPointSize(20)
        self.counter_display.setFont(font)
        self.counter_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        vbox.addWidget(self.counter_display)

        # 阈值消息
        self.threshold_label = QLabel("")
        self.threshold_label.setStyleSheet("color: red;")
        self.threshold_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        vbox.addWidget(self.threshold_label)

        group.setLayout(vbox)
        return group

    def on_counter_changed(self, value: int):
        """计数器变化槽"""
        self.counter_display.setText(f"计数: {value}")

    def on_threshold_reached(self, message: str):
        """阈值到达槽"""
        self.threshold_label.setText(message)

    # ======================================================================
    # 区域 3: 信号携带参数
    # ======================================================================
    def _build_signal_with_args(self):
        """
        信号参数联动示例:
          QSlider.valueChanged(int) → QProgressBar.setValue(int)
          QSpinBox.valueChanged(int) → 同上

        直接信号到信号的连接（无需中间槽函数）：
          slider.valueChanged.connect(progress.setValue)
        """
        group = QGroupBox("区域3: 信号参数联动")
        vbox = QVBoxLayout()

        # --- 滑块与 SpinBox 双向联动 ---
        hbox = QHBoxLayout()

        self.slider_linked = QSlider(Qt.Orientation.Horizontal)
        self.slider_linked.setRange(0, 100)
        hbox.addWidget(self.slider_linked)

        self.spin_linked = QSpinBox()
        self.spin_linked.setRange(0, 100)
        hbox.addWidget(self.spin_linked)
        vbox.addLayout(hbox)

        # 信号直接连到信号/槽，无需中间函数
        # connect() 返回 QMetaObject.Connection 对象，保存它以便后续断开
        self._conn_slider_to_spin = self.slider_linked.valueChanged.connect(
            self.spin_linked.setValue
        )
        # 双向联动：spin 变化也更新 slider
        self._conn_spin_to_slider = self.spin_linked.valueChanged.connect(
            self.slider_linked.setValue
        )

        # --- 进度条 ---
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)

        # 信号到信号的直接连接：slider 变化 → progress 更新
        # 保存 Connection 对象，用于后续 disconnect
        self._conn_slider_to_progress = self.slider_linked.valueChanged.connect(
            self.progress_bar.setValue
        )

        vbox.addWidget(self.progress_bar)

        # --- 额外：展示 disconnect ---
        toggle_btn = QPushButton("断开/重连 滑块→进度条")
        vbox.addWidget(toggle_btn)
        toggle_btn.clicked.connect(self.toggle_slider_progress_connection)

        group.setLayout(vbox)
        return group

    def toggle_slider_progress_connection(self):
        """切换滑块到进度条的连接状态 — 演示 disconnect
        
        关键: connect() 返回 QMetaObject.Connection 对象，
        必须保存它并用 disconnect(Connection) 断开，不能用 disconnect(绑定方法)。
        原因: Python 每次访问 obj.method 都创建新的 bound method 对象，
        而 PyQt6 内部用对象标识匹配连接，两次不同的 bound method 无法匹配。
        """
        if self._conn_slider_to_progress is not None:
            # 使用 Connection 对象断开，而非 bound method
            self.slider_linked.valueChanged.disconnect(self._conn_slider_to_progress)
            self._conn_slider_to_progress = None
            self.progress_bar.setFormat("（连接已断开）")
        else:
            # 重新连接并保存 Connection 对象
            self._conn_slider_to_progress = (
                self.slider_linked.valueChanged.connect(self.progress_bar.setValue)
            )
            self.progress_bar.setFormat("%p%")  # 恢复默认


# ============================================================================
# 程序入口
# ============================================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

# ============================================================================
# 关键知识点总结：
# ============================================================================
# 1. 信号 (Signal) — 事件发生时发射（emit），不知道谁会收到
# 2. 槽 (Slot) — Python 可调用对象，被信号触发时执行
# 3. connect(slot) — 连接信号到槽，连接可以建立多个
# 4. disconnect([slot]) — 断开连接，不带参数断开全部
# 5. 信号可携带任意 Python 类型参数
# 6. pyqtSignal 只能定义在 QObject 子类的类体中（类属性）
# 7. 信号可以直接连接到另一个信号（信号链）
# 8. lambda 连接时注意闭包变量捕获问题
# 9. Qt.ConnectionType: AutoConnection/DirectConnection/QueuedConnection（跨线程）
# 10. PyQt6 与 PyQt5 差异：枚举用 Enum 而非 int
