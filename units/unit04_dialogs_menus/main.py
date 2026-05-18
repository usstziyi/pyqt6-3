#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 4: 对话框与菜单
================================
学习目标:
  1. QMessageBox — 消息框（信息/警告/错误/询问）
  2. QFileDialog — 文件选择对话框
  3. QInputDialog — 输入对话框
  4. QColorDialog / QFontDialog — 颜色/字体选择
  5. QMenuBar / QMenu / QAction — 菜单栏
  6. QToolBar — 工具栏
  7. QStatusBar — 状态栏

参考:
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtwidgets/qdialog.html
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtwidgets/qmessagebox.html
"""

import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTextEdit, QGroupBox, QMessageBox,
    QFileDialog, QInputDialog, QColorDialog, QFontDialog, QDialog,
    QDialogButtonBox, QLineEdit, QFormLayout,
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QFont, QColor, QPalette


# ============================================================================
# 自定义对话框（QDialog 子类）
# ============================================================================
class CustomDialog(QDialog):
    """
    自定义 QDialog 示例。

    创建自定义对话框的标准模式:
      1. 继承 QDialog
      2. 构建 UI 布局
      3. 添加 QDialogButtonBox（标准确定/取消按钮）
      4. 通过 accepted/rejected 信号响应
      5. 使用 exec() 模态显示，或 show() 非模态显示
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("自定义对话框")
        self.resize(350, 200)

        layout = QVBoxLayout(self)

        # 表单内容
        form = QFormLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("请输入姓名")
        form.addRow("姓名:", self.name_edit)

        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText("请输入邮箱")
        form.addRow("邮箱:", self.email_edit)
        layout.addLayout(form)

        # 标准对话框按钮（确定/取消）
        # QDialogButtonBox 自动处理 accepted() / rejected() 信号
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)   # 确定 → accept()
        button_box.rejected.connect(self.reject)   # 取消 → reject()
        layout.addWidget(button_box)

    def get_data(self) -> dict:
        """获取表单数据（对话框 accept 后调用）"""
        return {
            "name": self.name_edit.text(),
            "email": self.email_edit.text(),
        }


# ============================================================================
# 主窗口
# ============================================================================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 4: 对话框与菜单")
        self.resize(650, 550)
        self.setMinimumSize(500, 400)

        # 文本编辑器（展示各类对话框的返回值）
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setPlaceholderText("对话框的返回值将显示在这里...")
        self.setCentralWidget(self.text_edit)

        # 初始化 UI
        self._setup_menu_bar()
        self._setup_tool_bar()
        self._setup_status_bar()

    # ======================================================================
    # 菜单栏
    # ======================================================================
    def _setup_menu_bar(self):
        """
        QMenuBar: 窗口顶部的菜单栏
          - menuBar() 获取菜单栏对象（自动创建）
          - addMenu(title) 添加菜单
          - QAction: 菜单项/工具栏按钮的抽象表示
        """
        menubar = self.menuBar()

        # --- 文件菜单 ---
        file_menu = menubar.addMenu("文件(&F)")  # &F = Alt+F 快捷键

        # QAction 表示一个"动作"
        # 可以放在菜单、工具栏、快捷键等多个位置
        open_action = QAction("打开(&O)", self)
        open_action.setShortcut("Ctrl+O")          # 快捷键
        open_action.setStatusTip("打开一个文件")     # 状态栏提示
        open_action.triggered.connect(self.on_open_file)
        file_menu.addAction(open_action)

        save_action = QAction("保存(&S)", self)
        save_action.setShortcut("Ctrl+S")
        save_action.setStatusTip("保存当前内容")
        save_action.triggered.connect(self.on_save_file)
        file_menu.addAction(save_action)

        file_menu.addSeparator()  # 分隔线

        exit_action = QAction("退出(&Q)", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)  # 直接连接窗口关闭
        file_menu.addAction(exit_action)

        # --- 对话框菜单 ---
        dialog_menu = menubar.addMenu("对话框(&D)")

        msg_action = QAction("消息框演示", self)
        msg_action.triggered.connect(self.on_message_box)
        dialog_menu.addAction(msg_action)

        input_action = QAction("输入对话框", self)
        input_action.triggered.connect(self.on_input_dialog)
        dialog_menu.addAction(input_action)

        custom_action = QAction("自定义对话框", self)
        custom_action.triggered.connect(self.on_custom_dialog)
        dialog_menu.addAction(custom_action)

        color_action = QAction("颜色对话框", self)
        color_action.triggered.connect(self.on_color_dialog)
        dialog_menu.addAction(color_action)

        font_action = QAction("字体对话框", self)
        font_action.triggered.connect(self.on_font_dialog)
        dialog_menu.addAction(font_action)

    # ======================================================================
    # 工具栏
    # ======================================================================
    def _setup_tool_bar(self):
        """
        QToolBar: 工具栏，可拖动的按钮集合
          - addToolBar(title) 添加工具栏
          - addAction(action) 将 Action 加入工具栏
          - setMovable(bool) 控制是否可拖动
        """
        toolbar = self.addToolBar("主工具栏")
        toolbar.setMovable(False)

        # 复用 QAction — 同一个 Action 可以同时出现在菜单和工具栏
        # 这里新建独立的 Action 用于工具栏按钮
        open_tb = QAction("打开", self)
        open_tb.setStatusTip("打开文件")
        open_tb.triggered.connect(self.on_open_file)
        toolbar.addAction(open_tb)

        toolbar.addSeparator()

        msg_tb = QAction("消息", self)
        msg_tb.triggered.connect(self.on_message_box)
        toolbar.addAction(msg_tb)

        input_tb = QAction("输入", self)
        input_tb.triggered.connect(self.on_input_dialog)
        toolbar.addAction(input_tb)

        custom_tb = QAction("自定义", self)
        custom_tb.triggered.connect(self.on_custom_dialog)
        toolbar.addAction(custom_tb)

        toolbar.addSeparator()

        # 工具栏按钮提示
        clear_tb = QAction("清空", self)
        clear_tb.triggered.connect(lambda: self.text_edit.clear())
        toolbar.addAction(clear_tb)

    # ======================================================================
    # 状态栏
    # ======================================================================
    def _setup_status_bar(self):
        """
        QStatusBar: 窗口底部的状态栏
          - showMessage(text, timeout=0)  显示临时消息
          - addPermanentWidget(widget)    添加永久部件（如进度条）
          - clearMessage()                清除临时消息
        """
        self.statusBar().showMessage("就绪", 3000)

    # ======================================================================
    # 对话框处理函数
    # ======================================================================
    def _log(self, text: str):
        """统一日志输出到文本编辑器"""
        self.text_edit.append(text)

    def on_open_file(self):
        """
        QFileDialog.getOpenFileName:
          返回 (文件路径, 过滤器) 的元组
          参数:
            - parent: 父窗口
            - caption: 对话框标题
            - directory: 初始目录（空字符串=当前目录）
            - filter: 文件类型过滤器
        """
        path, _ = QFileDialog.getOpenFileName(
            self,
            "打开文件",
            "",
            "Python 文件 (*.py);;文本文件 (*.txt);;所有文件 (*)"
        )
        if path:
            self._log(f"📂 打开文件: {path}")

    def on_save_file(self):
        """
        QFileDialog.getSaveFileName:
          返回 (文件路径, 过滤器)
          与 getOpenFileName 类似，但用于保存
        """
        path, _ = QFileDialog.getSaveFileName(
            self,
            "保存文件",
            "untitled.txt",
            "文本文件 (*.txt);;所有文件 (*)"
        )
        if path:
            self._log(f"💾 保存到: {path}")

    # ------------------------------------------------------------------
    # QMessageBox 系列
    # ------------------------------------------------------------------
    def on_message_box(self):
        """
        QMessageBox: 标准消息对话框

        静态方法（一行创建并显示）:
          QMessageBox.information(parent, title, text, buttons, defaultButton)
          QMessageBox.warning(...)
          QMessageBox.critical(...)
          QMessageBox.question(...)  → 返回点击的按钮
          QMessageBox.about(parent, title, text)
        """
        # 信息框
        QMessageBox.information(
            self, "信息", "这是一条信息消息。\n按确定关闭。"
        )

        # 警告框
        QMessageBox.warning(
            self, "警告", "磁盘空间不足！请清理后再试。"
        )

        # 询问框（带多个按钮，返回按钮值）
        reply = QMessageBox.question(
            self,
            "确认",
            "你确定要执行此操作吗？",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No |
            QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.No  # 默认按钮
        )

        # QMessageBox.StandardButton 是 Python Enum
        mapping = {
            QMessageBox.StandardButton.Yes: "是",
            QMessageBox.StandardButton.No: "否",
            QMessageBox.StandardButton.Cancel: "取消",
        }
        self._log(f"❓ 询问框结果: {mapping.get(reply, '未知')}")

        # 错误框
        # QMessageBox.critical(self, "错误", "发生了一个严重错误！")

    def on_input_dialog(self):
        """
        QInputDialog: 输入对话框

        静态方法:
          getText(parent, title, label, echo, text, flags)
            → (text, ok_pressed)
          getInt(parent, title, label, value, min, max, step)
            → (int_value, ok_pressed)
          getItem(parent, title, label, items, current, editable)
            → (item, ok_pressed)
        """
        # 文本输入
        text, ok = QInputDialog.getText(
            self, "输入", "请输入你的姓名:",
            QLineEdit.EchoMode.Normal, ""
        )
        if ok and text:
            self._log(f"📝 输入文本: {text}")

        # 整数输入
        age, ok = QInputDialog.getInt(
            self, "年龄", "请输入年龄:", 25, 0, 150, 1
        )
        if ok:
            self._log(f"🔢 输入年龄: {age}")

        # 下拉选择
        items = ["Python", "JavaScript", "Rust", "Go", "C++"]
        item, ok = QInputDialog.getItem(
            self, "选择", "请选择语言:", items, 0, False
        )
        if ok:
            self._log(f"🔽 选择: {item}")

    def on_custom_dialog(self):
        """
        显示自定义对话框（模态）
        exec() — 模态运行，阻塞直到关闭
        """
        dialog = CustomDialog(self)

        # exec() 返回 QDialog.DialogCode.Accepted 或 .Rejected
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            self._log(f"✅ 自定义对话框: 姓名={data['name']}, 邮箱={data['email']}")
        else:
            self._log("❌ 自定义对话框: 已取消")

    def on_color_dialog(self):
        """
        QColorDialog.getColor:
          → 返回 QColor 对象（有效）或 None（取消）
        """
        color = QColorDialog.getColor(Qt.GlobalColor.white, self, "选择颜色")
        if color.isValid():
            # 设置文本编辑器背景色
            palette = self.text_edit.palette()
            palette.setColor(QPalette.ColorRole.Base, color)
            self.text_edit.setPalette(palette)
            self._log(f"🎨 选择颜色: {color.name()}")

    def on_font_dialog(self):
        """
        QFontDialog.getFont:
          → (QFont, ok_pressed)
        """
        font, ok = QFontDialog.getFont(self)
        if ok:
            self.text_edit.setFont(font)
            self._log(f"🔤 选择字体: {font.family()}, {font.pointSize()}pt")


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
# 1. QMessageBox — 消息/警告/错误/询问框，静态方法一行搞定
# 2. QFileDialog — 打开/保存文件对话框，返回路径字符串
# 3. QInputDialog — 文本/整数/下拉选择输入框
# 4. QColorDialog / QFontDialog — 颜色和字体选择器
# 5. 自定义 QDialog — 继承、构建 UI、exec() 模态运行
# 6. QMenuBar → QMenu → QAction — 菜单栏三层结构
# 7. QToolBar — 工具栏，可复用 QAction
# 8. QStatusBar — 状态栏，showMessage() 显示临时消息
# 9. QAction — 动作抽象，同一 Action 可用于菜单/工具栏/快捷键
# 10. 键盘快捷键: setShortcut("Ctrl+O")，状态提示 setStatusTip()
