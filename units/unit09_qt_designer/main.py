#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 9: Qt Designer 工作流
================================
学习目标:
  1. 了解 Qt Designer 的使用方法
  2. 掌握 pyuic6 命令转换 .ui 文件为 Python 代码
  3. 掌握运行时加载 .ui 文件（两种方式）
  4. 理解信号/槽在 Designer 中的连接
  5. 掌握 Designer + Python 混合开发模式

参考:
  https://www.riverbankcomputing.com/static/Docs/PyQt6/designer.html
  https://www.riverbankcomputing.com/static/Docs/PyQt6/installation.html

Qt Designer 简介:
  - Qt Designer 是 Qt 提供的可视化界面设计工具
  - 通过拖拽控件设计布局，保存为 .ui (XML) 文件
  - .ui 文件可通过 pyuic6 转换为 Python 类
  - 也可在运行时用 uic.loadUi() 动态加载

双重开发模式:
  模式一（生成代码）: Designer → .ui → pyuic6 → .py → 继承/使用
  模式二（动态加载）: Designer → .ui → uic.loadUi() → 运行时加载

  本 Unit 展示两种模式，并按模式一写出一个可运行的示例。
"""

import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTextEdit, QGroupBox, QLineEdit,
    QMessageBox,
)
from PyQt6.QtCore import Qt


# ============================================================================
# 模式一：pyuic6 生成的代码（手动编写以模拟 Designer 输出）
# ============================================================================
#
# 实际工作流:
#   1. 打开 Qt Designer → 设计界面
#   2. 保存为 login_form.ui
#   3. 终端运行: pyuic6 login_form.ui -o ui_login_form.py
#   4. 在 Python 中 import 并使用生成的 Ui_LoginForm
#
# 本文件手动编写了等价的 Python 代码来模拟 pyuic6 输出，
# 以帮助理解生成的代码结构。

class Ui_LoginForm:
    """
    模拟 pyuic6 生成的类。
    
    生成的类命名规则: Ui_<窗体名>
    包含方法: setupUi(widget) — 设置所有子控件
    和 retranslateUi(widget) — 设置文本（支持国际化）
    """

    def setupUi(self, widget: QWidget):
        """设置 UI — 由 pyuic6 自动生成"""
        widget.setObjectName("LoginForm")
        widget.resize(400, 300)

        # 创建布局
        self.verticalLayout = QVBoxLayout(widget)
        self.verticalLayout.setContentsMargins(30, 30, 30, 30)
        self.verticalLayout.setSpacing(15)

        # 标题
        self.titleLabel = QLabel(widget)
        font = self.titleLabel.font()
        font.setPointSize(20)
        font.setBold(True)
        self.titleLabel.setFont(font)
        self.titleLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.titleLabel.setObjectName("titleLabel")
        self.verticalLayout.addWidget(self.titleLabel)

        # 用户名
        self.usernameLabel = QLabel(widget)
        self.usernameLabel.setObjectName("usernameLabel")
        self.verticalLayout.addWidget(self.usernameLabel)

        self.usernameInput = QLineEdit(widget)
        self.usernameInput.setObjectName("usernameInput")
        self.usernameInput.setPlaceholderText("请输入用户名")
        self.verticalLayout.addWidget(self.usernameInput)

        # 密码
        self.passwordLabel = QLabel(widget)
        self.passwordLabel.setObjectName("passwordLabel")
        self.verticalLayout.addWidget(self.passwordLabel)

        self.passwordInput = QLineEdit(widget)
        self.passwordInput.setObjectName("passwordInput")
        self.passwordInput.setEchoMode(QLineEdit.EchoMode.Password)
        self.passwordInput.setPlaceholderText("请输入密码")
        self.verticalLayout.addWidget(self.passwordInput)

        # 登录按钮
        self.loginButton = QPushButton(widget)
        self.loginButton.setObjectName("loginButton")
        self.verticalLayout.addWidget(self.loginButton)

        # 状态标签
        self.statusLabel = QLabel(widget)
        self.statusLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.statusLabel.setObjectName("statusLabel")
        self.verticalLayout.addWidget(self.statusLabel)

        self.verticalLayout.addStretch()

        self.retranslateUi(widget)
        # 自动连接 Designer 中定义的信号/槽
        # QtCore.QMetaObject.connectSlotsByName(widget)

    def retranslateUi(self, widget: QWidget):
        """设置文本 — 由 pyuic6 生成（支持国际化）"""
        widget.setWindowTitle("用户登录")
        self.titleLabel.setText("🔐 用户登录")
        self.usernameLabel.setText("用户名")
        self.passwordLabel.setText("密码")
        self.loginButton.setText("登 录")
        self.statusLabel.setText("")


# ============================================================================
# 登录窗口（使用生成的 Ui_LoginForm）
# ============================================================================
class LoginWindow(QWidget):
    """
    使用 pyuic6 生成代码的标准模式:
      继承 QWidget + 实例化 Ui_LoginForm

    两种写法:
      # 写法一：组合（推荐）
      class LoginWindow(QWidget):
          def __init__(self):
              super().__init__()
              self.ui = Ui_LoginForm()
              self.ui.setupUi(self)

      # 写法二：多重继承（简洁但可能有命名冲突）
      class LoginWindow(QWidget, Ui_LoginForm):
          def __init__(self):
              super().__init__()
              self.setupUi(self)
    """

    def __init__(self):
        super().__init__()
        # 实例化 Ui 类并设置到 self
        self.ui = Ui_LoginForm()
        self.ui.setupUi(self)

        # 连接信号/槽（手动编写业务逻辑）
        self.ui.loginButton.clicked.connect(self.on_login)

    def on_login(self):
        """登录逻辑"""
        username = self.ui.usernameInput.text()
        password = self.ui.passwordInput.text()

        if not username or not password:
            self.ui.statusLabel.setText("❌ 用户名和密码不能为空")
            self.ui.statusLabel.setStyleSheet("color: red;")
            return

        # 模拟验证
        if username == "admin" and password == "123456":
            self.ui.statusLabel.setText("✅ 登录成功！")
            self.ui.statusLabel.setStyleSheet("color: green;")
        else:
            self.ui.statusLabel.setText("❌ 用户名或密码错误")
            self.ui.statusLabel.setStyleSheet("color: red;")


# ============================================================================
# 主窗口
# ============================================================================
class MainWindow(QMainWindow):
    """展示 Qt Designer 工作流的主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 9: Qt Designer 工作流")
        self.resize(600, 600)
        self.setMinimumSize(450, 400)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # 信息区域
        layout.addWidget(self._build_info_section())

        # 登录窗口嵌入
        layout.addWidget(self._build_embedded_login())

    def _build_info_section(self):
        """Qt Designer 工作流说明"""
        group = QGroupBox("Qt Designer 工作流说明")
        vbox = QVBoxLayout()

        info = QTextEdit()
        info.setReadOnly(True)
        info.setMaximumHeight(180)
        info.setHtml("""
        <h3>🔧 Qt Designer 工作流</h3>
        <ol>
          <li>打开 Qt Designer，拖拽控件设计界面</li>
          <li>保存为 <code>.ui</code> 文件（XML 格式）</li>
          <li>使用 <code>pyuic6</code> 转换：
            <pre>pyuic6 input.ui -o output.py</pre>
          </li>
          <li>在 Python 中导入生成的类：
            <pre>from ui_login import Ui_LoginForm</pre>
          </li>
          <li>继承/组合使用生成的 UI 类，添加业务逻辑</li>
        </ol>
        <h3>📝 运行时动态加载（无需 pyuic6）</h3>
        <pre>
from PyQt6 import uic
uic.loadUi('login_form.ui', self)
        </pre>
        <h3>⚠️ 注意事项</h3>
        <ul>
          <li>pyuic6 需要在终端运行，不是 Python 函数</li>
          <li>生成的代码不要手改（会被重新生成覆盖）</li>
          <li>业务逻辑应写在独立文件中</li>
          <li>Designer 中可设置 objectName，用于 QSS/CSS 选择器</li>
        </ul>
        """)
        vbox.addWidget(info)

        group.setLayout(vbox)
        return group

    def _build_embedded_login(self):
        """嵌入登录窗口"""
        group = QGroupBox("登录窗口（模拟 pyuic6 生成的代码）")
        vbox = QVBoxLayout()

        # 创建 LoginWindow 实例并嵌入
        self.login_window = LoginWindow()
        vbox.addWidget(self.login_window)

        # 提示
        hint = QLabel("💡 提示: 用户名 admin，密码 123456")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet("color: gray; margin-top: 5px;")
        vbox.addWidget(hint)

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
# 1. Qt Designer — 可视化拖拽设计界面
# 2. .ui 文件 — XML 格式的界面描述文件
# 3. pyuic6 — 将 .ui 转换为 Python 类的命令行工具
# 4. uic.loadUi() — 运行时动态加载 .ui（无需预编译）
# 5. Ui_Form 类 — pyuic6 生成的类，包含所有子控件为属性
# 6. setupUi(self) — 在传入 widget 上构建 UI
# 7. 组合模式优于多重继承 — 避免命名冲突
# 8. 不要在生成的代码中写业务逻辑 — 改为继承/组合后添加
# 9. Designer 中设置 objectName → QSS 中使用 #objectName 选择器
# 10. designer.exe 随 PyQt6 安装，路径在 Python 环境 Scripts/ 下
