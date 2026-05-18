#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 2: 布局管理器与基础控件
================================
学习目标:
  1. 掌握 QVBoxLayout / QHBoxLayout / QGridLayout / QFormLayout
  2. 熟悉基础控件: QPushButton, QLineEdit, QTextEdit, QLabel, QComboBox, QCheckBox, QRadioButton
  3. 理解布局嵌套（layout nesting）
  4. 了解 SizePolicy 与弹性空间

参考:
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtwidgets/qboxlayout.html
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtwidgets/qgridlayout.html
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtwidgets/qpushbutton.html
"""

import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout, QGridLayout, QFormLayout, QGroupBox,
    QLabel, QPushButton, QLineEdit, QTextEdit, QComboBox, QCheckBox,
    QRadioButton, QButtonGroup, QSpinBox, QSlider, QProgressBar,
    QSpacerItem, QSizePolicy,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


# ============================================================================
# 主窗口
# ============================================================================
class MainWindow(QMainWindow):
    """
    本单元展示几种核心布局管理器的用法。

    为什么需要布局管理器？
      - 窗口缩放时自动调整子控件位置和大小
      - 避免手动计算 x, y, w, h（setGeometry）
      - 支持不同分辨率和 DPI 设置
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 2: 布局与基础控件")
        self.resize(750, 600)
        self.setMinimumSize(500, 400)

        # 最外层用垂直布局，里面放多个 GroupBox（分组框）
        # QScrollArea 更适合内容超出窗口的情况，这里手动控制
        outer_widget = QWidget()
        self.setCentralWidget(outer_widget)
        outer_layout = QVBoxLayout(outer_widget)

        # 逐区域构建
        outer_layout.addWidget(self._build_horizontal_layout_demo())
        outer_layout.addWidget(self._build_grid_layout_demo())
        outer_layout.addWidget(self._build_form_layout_demo())
        outer_layout.addWidget(self._build_controls_demo())

        # 末尾加弹性空间，让内容从顶部开始排列（而非拉伸填满）
        outer_layout.addStretch()

    # ------------------------------------------------------------------
    # 区域一：水平和垂直布局
    # ------------------------------------------------------------------
    def _build_horizontal_layout_demo(self):
        """
        QHBoxLayout: 水平排列，从左到右
        QVBoxLayout: 垂直排列，从上到下

        常用方法:
          addWidget(widget, stretch=0, alignment=0)
          addStretch(stretch=1)  — 添加弹性空间
          addSpacing(size)       — 添加固定间距(px)
          setSpacing(spacing)    — 设置控件间默认间距
          setContentsMargins(l, t, r, b) — 设置外边距
        """
        group = QGroupBox("QHBoxLayout 水平布局 & QVBoxLayout 垂直布局")
        # QGroupBox: 带标题边框的容器

        # 外层水平布局
        hbox = QHBoxLayout()

        # --- 左侧：垂直布局 ---
        vbox_left = QVBoxLayout()

        # 普通按钮
        btn_normal = QPushButton("普通按钮")
        # setToolTip: 鼠标悬停时的提示文字
        btn_normal.setToolTip("这是一个普通按钮")
        vbox_left.addWidget(btn_normal)

        # 不可点击按钮
        btn_disabled = QPushButton("禁用按钮")
        btn_disabled.setEnabled(False)  # disabled 状态
        vbox_left.addWidget(btn_disabled)

        # 可勾选按钮（toggle button）
        btn_toggle = QPushButton("可勾选按钮")
        btn_toggle.setCheckable(True)
        btn_toggle.setChecked(True)
        btn_toggle.setToolTip("点击切换选中状态")
        vbox_left.addWidget(btn_toggle)

        # 带图标的按钮（暂无图标文件，用文本 + 样式代替）
        btn_shortcut = QPushButton("默认按钮（回车触发）  ")
        # setDefault + setAutoDefault: 对话框中回车键触发
        btn_shortcut.setDefault(True)
        btn_shortcut.setAutoDefault(True)
        vbox_left.addWidget(btn_shortcut)

        hbox.addLayout(vbox_left)  # addLayout: 嵌套布局

        # --- 右侧：另一个垂直布局演示文本控件 ---
        vbox_right = QVBoxLayout()

        # QLabel: 文本标签
        lbl_name = QLabel("姓名:")
        vbox_right.addWidget(lbl_name)

        # QLineEdit: 单行文本输入框
        #   - setPlaceholderText: 占位符文字（输入框为空时显示）
        #   - EchoMode: Password(密码模式), Normal(普通模式), NoEcho(不显示)
        line_edit = QLineEdit()
        line_edit.setPlaceholderText("请输入你的姓名...")
        line_edit.setMaxLength(20)  # 最大输入长度
        vbox_right.addWidget(line_edit)

        # QTextEdit: 多行富文本编辑框
        lbl_bio = QLabel("简介:")
        vbox_right.addWidget(lbl_bio)
        text_edit = QTextEdit()
        text_edit.setPlaceholderText("写点什么吧...")
        text_edit.setMaximumHeight(100)  # 限制高度
        vbox_right.addWidget(text_edit)

        hbox.addLayout(vbox_right)

        group.setLayout(hbox)
        return group

    # ------------------------------------------------------------------
    # 区域二：网格布局
    # ------------------------------------------------------------------
    def _build_grid_layout_demo(self):
        """
        QGridLayout: 网格布局，按 (row, col) 坐标放置控件

        addWidget(widget, row, col, rowSpan=1, colSpan=1, alignment=0)
          rowSpan: 跨行数
          colSpan: 跨列数

        适合: 表单、仪表盘、计算器布局等需要行列对齐的场景
        """
        group = QGroupBox("QGridLayout 网格布局")
        grid = QGridLayout()

        # 设置行列之间的间距
        grid.setSpacing(10)

        # --- 第一行：标题 ---
        title = QLabel("网格布局示例 — 模拟登录表单")
        title_font = QFont()
        title_font.setBold(True)
        title.setFont(title_font)
        # 跨两列，居中
        grid.addWidget(title, 0, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)

        # --- 第二行 ---
        grid.addWidget(QLabel("用户名:"), 1, 0)
        grid.addWidget(QLineEdit(), 1, 1)

        # --- 第三行 ---
        grid.addWidget(QLabel("密码:"), 2, 0)

        pwd_input = QLineEdit()
        pwd_input.setEchoMode(QLineEdit.EchoMode.Password)  # 密码模式
        pwd_input.setPlaceholderText("输入密码")
        grid.addWidget(pwd_input, 2, 1)

        # --- 第四行 ---
        grid.addWidget(QCheckBox("记住我"), 3, 0)
        grid.addWidget(QPushButton("登录"), 3, 1)

        # --- 第五行：跨列按钮 ---
        register_btn = QPushButton("注册新账号")
        grid.addWidget(register_btn, 4, 0, 1, 2)  # 跨 2 列

        group.setLayout(grid)
        return group

    # ------------------------------------------------------------------
    # 区域三：表单布局
    # ------------------------------------------------------------------
    def _build_form_layout_demo(self):
        """
        QFormLayout: 两列表单布局
          - 左列: 标签 (Label)
          - 右列: 输入域 (Field)

        addRow(label, field)    — 添加一行
        addRow(label)           — 添加单行标签
        addRow(widget)          — 添加跨两列的控件

        QFormLayout 是对 QGridLayout 的特化，适合标准表单场景。
        """
        group = QGroupBox("QFormLayout 表单布局")
        form = QFormLayout()

        # QComboBox: 下拉选择框
        combo = QComboBox()
        combo.addItems(["初级", "中级", "高级", "专家"])
        combo.setCurrentIndex(1)  # 默认选中第二个
        form.addRow("难度等级:", combo)

        # QSpinBox: 整数调节框
        spin = QSpinBox()
        spin.setRange(1, 100)
        spin.setValue(25)
        spin.setSuffix(" %")   # 后缀
        spin.setPrefix("")     # 前缀（如有需要）
        form.addRow("完成进度:", spin)

        # QSlider: 滑块
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(0, 100)
        slider.setValue(50)
        form.addRow("满意度:", slider)

        # QProgressBar: 进度条
        progress = QProgressBar()
        progress.setRange(0, 100)
        progress.setValue(75)
        form.addRow("总体进度:", progress)

        group.setLayout(form)
        return group

    # ------------------------------------------------------------------
    # 区域四：单选/复选/按钮组
    # ------------------------------------------------------------------
    def _build_controls_demo(self):
        """
        QCheckBox: 复选框（多选）
        QRadioButton + QButtonGroup: 单选按钮组
        """
        group = QGroupBox("选择控件")
        vbox = QVBoxLayout()

        # --- 复选框组（多选） ---
        vbox.addWidget(QLabel("你喜欢哪些语言？（多选）"))
        check_hbox = QHBoxLayout()
        self.check_python = QCheckBox("Python")
        self.check_python.setChecked(True)  # 默认勾选
        self.check_js = QCheckBox("JavaScript")
        self.check_rust = QCheckBox("Rust")
        self.check_cpp = QCheckBox("C++")

        for cb in [self.check_python, self.check_js, self.check_rust, self.check_cpp]:
            check_hbox.addWidget(cb)
        check_hbox.addStretch()
        vbox.addLayout(check_hbox)

        # --- 单选按钮组 ---
        vbox.addWidget(QLabel("你的主语言是？（单选）"))

        radio_hbox = QHBoxLayout()
        # QButtonGroup 确保按钮之间互斥（只能选一个）
        # 注意：QButtonGroup 不是 widget，不需要加入到 layout 中
        self.radio_group = QButtonGroup()

        for i, lang in enumerate(["Python", "JavaScript", "Rust", "C++"]):
            radio = QRadioButton(lang)
            if i == 0:
                radio.setChecked(True)  # 默认选中第一个
            radio_hbox.addWidget(radio)
            self.radio_group.addButton(radio, i)  # 绑定 id

        radio_hbox.addStretch()
        vbox.addLayout(radio_hbox)

        group.setLayout(vbox)
        return group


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
# 1. QVBoxLayout — 垂直排列，QHBoxLayout — 水平排列
# 2. QGridLayout — 网格排列，按 (row, col) 放置
# 3. QFormLayout — 两列表单，左标签右输入
# 4. 布局可嵌套：addLayout() 在布局中嵌入另一个布局
# 5. addStretch() — 弹性空间，挤压/填充空白区域
# 6. QGroupBox — 带标题的容器框，组织相关控件
# 7. QButtonGroup — 使多个 QRadioButton 互斥
# 8. SizePolicy — 控制控件如何随父容器缩放（默认值通常够用）
