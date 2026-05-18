#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 8: QSS 样式表（Qt Style Sheets）
================================
学习目标:
  1. 掌握 QSS 基本语法（选择器 + 属性）
  2. 理解盒模型（margin/border/padding/content）
  3. 伪状态选择器（:hover, :pressed, :checked, :disabled）
  4. 子控件选择器
  5. 实现主题切换（亮色/暗色）
  6. 全局 vs 局部样式

参考:
  https://doc.qt.io/qt-6/stylesheet-reference.html
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtwidgets/qwidget.html#styleSheet-prop

QSS 语法:
  选择器 {
      属性: 值;
      子控件::伪状态 {
          属性: 值;
      }
  }

常用选择器:
  QWidget         — 类型选择器
  #objectName     — ID 选择器
  .className      — 类选择器（需 setProperty）
  QWidget QLabel  — 后代选择器
  QWidget > QLabel — 直接子选择器
"""

import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QComboBox,
    QSlider, QProgressBar, QCheckBox, QRadioButton, QGroupBox,
    QTabWidget, QSpinBox,
)
from PyQt6.QtCore import Qt


# ============================================================================
# QSS 主题定义
# ============================================================================
# 亮色主题
LIGHT_THEME = """
/* ========== 全局样式 ========== */
QMainWindow, QWidget {
    background-color: #F5F6FA;
    color: #2C3E50;
    font-family: -apple-system, "Helvetica Neue", "PingFang SC", sans-serif;
    font-size: 13px;
}

/* ========== QGroupBox ========== */
QGroupBox {
    border: 1px solid #D5D8DC;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 16px;
    padding: 16px 12px 12px 12px;
    background-color: #FFFFFF;
    font-weight: bold;
    color: #2C3E50;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 4px 12px;
    color: #3498DB;
}

/* ========== QPushButton ========== */
QPushButton {
    background-color: #3498DB;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-weight: bold;
    min-height: 20px;
}
QPushButton:hover {
    background-color: #2980B9;
}
QPushButton:pressed {
    background-color: #21618C;
}
QPushButton:disabled {
    background-color: #BDC3C7;
    color: #95A5A6;
}

/* 特殊样式按钮（通过 objectName 选择） */
QPushButton#btn_danger {
    background-color: #E74C3C;
}
QPushButton#btn_danger:hover {
    background-color: #C0392B;
}
QPushButton#btn_success {
    background-color: #27AE60;
}
QPushButton#btn_success:hover {
    background-color: #1E8449;
}
QPushButton#btn_warning {
    background-color: #F39C12;
}
QPushButton#btn_warning:hover {
    background-color: #D68910;
}

/* ========== QLineEdit ========== */
QLineEdit {
    border: 2px solid #D5D8DC;
    border-radius: 6px;
    padding: 8px 12px;
    background-color: #FFFFFF;
    selection-background-color: #3498DB;
    selection-color: white;
}
QLineEdit:focus {
    border-color: #3498DB;
}
QLineEdit:disabled {
    background-color: #ECF0F1;
    color: #95A5A6;
}

/* ========== QTextEdit ========== */
QTextEdit {
    border: 2px solid #D5D8DC;
    border-radius: 6px;
    padding: 8px;
    background-color: #FFFFFF;
    selection-background-color: #3498DB;
}

/* ========== QComboBox ========== */
QComboBox {
    border: 2px solid #D5D8DC;
    border-radius: 6px;
    padding: 8px 12px;
    background-color: #FFFFFF;
    min-width: 120px;
}
QComboBox:hover {
    border-color: #3498DB;
}
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 30px;
    border-left: 1px solid #D5D8DC;
    border-top-right-radius: 6px;
    border-bottom-right-radius: 6px;
    background-color: #F8F9FA;
}
QComboBox QAbstractItemView {
    border: 1px solid #D5D8DC;
    border-radius: 4px;
    background-color: #FFFFFF;
    selection-background-color: #3498DB;
    selection-color: white;
    outline: none;
}

/* ========== QSlider ========== */
QSlider::groove:horizontal {
    height: 6px;
    background-color: #D5D8DC;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background-color: #3498DB;
    width: 18px;
    height: 18px;
    margin: -6px 0;
    border-radius: 9px;
}
QSlider::handle:horizontal:hover {
    background-color: #2980B9;
}
QSlider::sub-page:horizontal {
    background-color: #3498DB;
    border-radius: 3px;
}

/* ========== QProgressBar ========== */
QProgressBar {
    border: none;
    border-radius: 6px;
    text-align: center;
    background-color: #ECF0F1;
    height: 22px;
}
QProgressBar::chunk {
    background-color: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #3498DB, stop:1 #2ECC71
    );
    border-radius: 6px;
}

/* ========== QCheckBox, QRadioButton ========== */
QCheckBox, QRadioButton {
    spacing: 8px;
    color: #2C3E50;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #D5D8DC;
    border-radius: 4px;
    background-color: #FFFFFF;
}
QCheckBox::indicator:checked {
    background-color: #3498DB;
    border-color: #3498DB;
    /* 内嵌对勾 */
    border-image: none;
}
QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #D5D8DC;
    border-radius: 9px;
    background-color: #FFFFFF;
}
QRadioButton::indicator:checked {
    background-color: #3498DB;
    border-color: #3498DB;
}

/* ========== QTabWidget / QTabBar ========== */
QTabWidget::pane {
    border: 1px solid #D5D8DC;
    border-radius: 6px;
    background-color: #FFFFFF;
}
QTabBar::tab {
    background-color: #ECF0F1;
    border: 1px solid #D5D8DC;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 8px 20px;
    margin-right: 2px;
    color: #7F8C8D;
}
QTabBar::tab:selected {
    background-color: #FFFFFF;
    color: #3498DB;
    font-weight: bold;
}
QTabBar::tab:hover:!selected {
    background-color: #F8F9FA;
    color: #2C3E50;
}

/* ========== QSpinBox ========== */
QSpinBox {
    border: 2px solid #D5D8DC;
    border-radius: 6px;
    padding: 6px 10px;
    background-color: #FFFFFF;
}
QSpinBox:focus {
    border-color: #3498DB;
}
"""

# 暗色主题
DARK_THEME = """
QMainWindow, QWidget {
    background-color: #1E1E2E;
    color: #CDD6F4;
    font-family: -apple-system, "Helvetica Neue", "PingFang SC", sans-serif;
    font-size: 13px;
}

QGroupBox {
    border: 1px solid #45475A;
    border-radius: 8px;
    margin-top: 12px;
    padding: 16px 12px 12px 12px;
    background-color: #313244;
    font-weight: bold;
    color: #CDD6F4;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 4px 12px;
    color: #89B4FA;
}

QPushButton {
    background-color: #89B4FA;
    color: #1E1E2E;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-weight: bold;
    min-height: 20px;
}
QPushButton:hover {
    background-color: #74C7EC;
}
QPushButton:pressed {
    background-color: #45475A;
    color: #CDD6F4;
}
QPushButton:disabled {
    background-color: #45475A;
    color: #585B70;
}

QPushButton#btn_danger {
    background-color: #F38BA8;
    color: #1E1E2E;
}
QPushButton#btn_danger:hover {
    background-color: #EBA0AC;
}
QPushButton#btn_success {
    background-color: #A6E3A1;
    color: #1E1E2E;
}
QPushButton#btn_success:hover {
    background-color: #94E2D5;
}

QLineEdit, QTextEdit {
    border: 2px solid #45475A;
    border-radius: 6px;
    padding: 8px 12px;
    background-color: #313244;
    color: #CDD6F4;
    selection-background-color: #89B4FA;
    selection-color: #1E1E2E;
}
QLineEdit:focus, QTextEdit:focus {
    border-color: #89B4FA;
}

QComboBox {
    border: 2px solid #45475A;
    border-radius: 6px;
    padding: 8px 12px;
    background-color: #313244;
    color: #CDD6F4;
    min-width: 120px;
}
QComboBox::drop-down {
    border-left: 1px solid #45475A;
    background-color: #45475A;
    border-top-right-radius: 6px;
    border-bottom-right-radius: 6px;
    width: 30px;
}
QComboBox QAbstractItemView {
    border: 1px solid #45475A;
    background-color: #313244;
    color: #CDD6F4;
    selection-background-color: #89B4FA;
}

QSlider::groove:horizontal {
    height: 6px;
    background-color: #45475A;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background-color: #89B4FA;
    width: 18px;
    height: 18px;
    margin: -6px 0;
    border-radius: 9px;
}
QSlider::sub-page:horizontal {
    background-color: #89B4FA;
    border-radius: 3px;
}

QProgressBar {
    border: none;
    border-radius: 6px;
    background-color: #313244;
    color: #CDD6F4;
    text-align: center;
    height: 22px;
}
QProgressBar::chunk {
    background-color: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #89B4FA, stop:1 #A6E3A1
    );
    border-radius: 6px;
}

QCheckBox::indicator, QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #45475A;
    background-color: #313244;
}
QCheckBox::indicator, QRadioButton::indicator {
    border-radius: 4px;
}
QCheckBox::indicator:checked {
    background-color: #89B4FA;
    border-color: #89B4FA;
}
QRadioButton::indicator {
    border-radius: 9px;
}
QRadioButton::indicator:checked {
    background-color: #89B4FA;
    border-color: #89B4FA;
}

QTabWidget::pane {
    border: 1px solid #45475A;
    background-color: #313244;
}
QTabBar::tab {
    background-color: #1E1E2E;
    border: 1px solid #45475A;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 8px 20px;
    margin-right: 2px;
    color: #6C7086;
}
QTabBar::tab:selected {
    background-color: #313244;
    color: #89B4FA;
    font-weight: bold;
}
QTabBar::tab:hover:!selected {
    background-color: #45475A;
}

QSpinBox {
    border: 2px solid #45475A;
    border-radius: 6px;
    padding: 6px 10px;
    background-color: #313244;
    color: #CDD6F4;
}
QSpinBox:focus {
    border-color: #89B4FA;
}
"""


# ============================================================================
# 主窗口
# ============================================================================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 8: QSS 样式表")
        self.resize(700, 600)
        self.setMinimumSize(500, 400)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # 主题切换按钮
        theme_row = QHBoxLayout()

        self.current_theme_label = QLabel("当前主题: 亮色 ☀️")
        self.current_theme_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        theme_row.addWidget(self.current_theme_label)

        theme_row.addStretch()

        btn_light = QPushButton("☀️ 亮色")
        btn_light.clicked.connect(lambda: self.apply_theme("light"))
        theme_row.addWidget(btn_light)

        btn_dark = QPushButton("🌙 暗色")
        btn_dark.clicked.connect(lambda: self.apply_theme("dark"))
        theme_row.addWidget(btn_dark)
        layout.addLayout(theme_row)

        # 控件展示区
        layout.addWidget(self._build_styled_widgets())

        # QTabWidget 展示
        tabs = QTabWidget()
        tabs.addTab(self._build_form_tab(), "表单控件")
        tabs.addTab(self._build_text_tab(), "文本编辑")
        tabs.addTab(self._build_notes_tab(), "QSS 语法参考")
        layout.addWidget(tabs)

    def _build_styled_widgets(self):
        """带样式的控件展示"""
        group = QGroupBox("样式化控件预览")
        vbox = QVBoxLayout()

        # 按钮行
        btn_row = QHBoxLayout()
        for text, obj_name in [
            ("普通按钮", ""),
            ("危险按钮", "btn_danger"),
            ("成功按钮", "btn_success"),
            ("警告按钮", "btn_warning"),
        ]:
            btn = QPushButton(text)
            if obj_name:
                btn.setObjectName(obj_name)
            btn_row.addWidget(btn)
        vbox.addLayout(btn_row)

        # 进度条 + 滑块联动
        self.progress = QProgressBar()
        self.progress.setValue(65)
        vbox.addWidget(self.progress)

        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setValue(65)
        slider.valueChanged.connect(self.progress.setValue)
        vbox.addWidget(slider)

        # 复选框 + 下拉框
        ctrl_row = QHBoxLayout()
        self.checkbox1 = QCheckBox("启用功能 A")
        self.checkbox1.setChecked(True)
        ctrl_row.addWidget(self.checkbox1)

        self.checkbox2 = QCheckBox("启用功能 B")
        ctrl_row.addWidget(self.checkbox2)

        self.combo = QComboBox()
        self.combo.addItems(["选项 1", "选项 2", "选项 3", "选项 4"])
        ctrl_row.addWidget(self.combo)

        self.spin = QSpinBox()
        self.spin.setRange(1, 100)
        self.spin.setValue(42)
        ctrl_row.addWidget(self.spin)
        vbox.addLayout(ctrl_row)

        group.setLayout(vbox)
        return group

    def _build_form_tab(self):
        """表单控件页"""
        widget = QWidget()
        vbox = QVBoxLayout(widget)

        name_input = QLineEdit()
        name_input.setPlaceholderText("输入姓名")
        vbox.addWidget(QLabel("姓名:"))
        vbox.addWidget(name_input)

        email_input = QLineEdit()
        email_input.setPlaceholderText("输入邮箱")
        vbox.addWidget(QLabel("邮箱:"))
        vbox.addWidget(email_input)

        radio_row = QHBoxLayout()
        radio_row.addWidget(QRadioButton("选项 A"))
        radio_row.addWidget(QRadioButton("选项 B"))
        radio_row.addWidget(QRadioButton("选项 C"))
        radio_row.addStretch()
        vbox.addLayout(radio_row)

        vbox.addStretch()
        return widget

    def _build_text_tab(self):
        """文本编辑页"""
        widget = QWidget()
        vbox = QVBoxLayout(widget)

        text_edit = QTextEdit()
        text_edit.setPlaceholderText("在这里输入文本...")
        vbox.addWidget(text_edit)

        return widget

    def _build_notes_tab(self):
        """QSS 语法参考"""
        widget = QWidget()
        vbox = QVBoxLayout(widget)

        notes = QTextEdit()
        notes.setReadOnly(True)
        notes.setHtml("""
        <h2>QSS 语法速查</h2>
        <h3>选择器</h3>
        <ul>
          <li><code>QPushButton</code> — 类型选择器</li>
          <li><code>#objectName</code> — ID 选择器</li>
          <li><code>QWidget &gt; QPushButton</code> — 直接子选择器</li>
          <li><code>QWidget QPushButton</code> — 后代选择器</li>
        </ul>
        <h3>伪状态</h3>
        <ul>
          <li><code>:hover</code> — 鼠标悬停</li>
          <li><code>:pressed</code> — 按下</li>
          <li><code>:checked</code> — 选中</li>
          <li><code>:disabled</code> — 禁用</li>
          <li><code>:focus</code> — 聚焦</li>
          <li><code>:selected</code> — 被选</li>
        </ul>
        <h3>子控件</h3>
        <ul>
          <li><code>::title</code> — GroupBox 标题</li>
          <li><code>::drop-down</code> — ComboBox 下拉按钮</li>
          <li><code>::groove</code> — Slider 轨道</li>
          <li><code>::handle</code> — Slider 滑块</li>
          <li><code>::chunk</code> — ProgressBar 进度块</li>
        </ul>
        <h3>盒模型</h3>
        <pre>margin → border → padding → content</pre>
        <h3>颜色格式</h3>
        <ul>
          <li><code>#RRGGBB</code>, <code>#AARRGGBB</code></li>
          <li><code>rgb(r, g, b)</code>, <code>rgba(r, g, b, a)</code></li>
          <li><code>qlineargradient(...)</code> — 线性渐变</li>
        </ul>
        """)
        vbox.addWidget(notes)

        return widget

    def apply_theme(self, theme: str):
        """全局应用主题"""
        if theme == "light":
            qss = LIGHT_THEME
            self.current_theme_label.setText("当前主题: 亮色 ☀️")
        else:
            qss = DARK_THEME
            self.current_theme_label.setText("当前主题: 暗色 🌙")

        # app.setStyleSheet() → 全局生效
        QApplication.instance().setStyleSheet(qss)
        # 注意：子控件的 setStyleSheet 优先级高于全局
        # 需要重新设置局部样式


# ============================================================================
# 程序入口
# ============================================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    # 初始应用亮色主题
    window.apply_theme("light")
    window.show()
    sys.exit(app.exec())

# ============================================================================
# 关键知识点总结：
# ============================================================================
# 1. QSS 语法: 选择器 { 属性: 值; }
# 2. 全局样式: app.setStyleSheet() — 影响整个应用
# 3. 局部样式: widget.setStyleSheet() — 只影响该控件及子控件
# 4. ID 选择器: #objectName — 用 setObjectName() 设置
# 5. 伪状态: :hover, :pressed, :checked, :disabled, :focus
# 6. 子控件: ::title, ::drop-down, ::groove, ::handle, ::chunk
# 7. 盒模型: margin(外边距) → border(边框) → padding(内边距) → content(内容)
# 8. 颜色: #RRGGBB, rgba(r,g,b,a), qlineargradient
# 9. 属性: background-color, color, border, border-radius, padding, font
# 10. 继承: 父控件样式会影响子控件（除非子控件覆盖）
