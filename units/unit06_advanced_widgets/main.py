#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 6: 高级控件与自定义绘制
================================
学习目标:
  1. QTabWidget — 多页标签控件
  2. QDockWidget — 可停靠/浮动窗口
  3. QStackedWidget — 页面堆栈切换
  4. QSplitter — 可拖拽分割条
  5. QScrollArea — 滚动区域
  6. 自定义 QWidget + paintEvent() — 自定义绘制
  7. QGraphicsView / QGraphicsScene — 2D 图形框架

参考:
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtwidgets/qtabwidget.html
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtwidgets/qgraphicsview.html
"""

import sys
import math
import random
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QListWidget, QTextEdit, QGroupBox,
    QTabWidget, QDockWidget, QStackedWidget, QSplitter,
    QScrollArea, QGraphicsView, QGraphicsScene,
    QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsTextItem,
    QGraphicsItem,
)
from PyQt6.QtCore import Qt, QRectF, QPointF, QTimer, QSize
from PyQt6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont, QPainterPath,
    QLinearGradient, QRadialGradient, QPolygonF,
)


# ============================================================================
# 自定义绘制 Widget — 饼图
# ============================================================================
class PieChartWidget(QWidget):
    """
    自定义 QWidget，重写 paintEvent() 实现自定义绘制。

    绘制链路:
      update() → paintEvent(event) → QPainter
        - update() 标记需要重绘
        - 事件循环收集多个 update() 合并为一次 paintEvent()
        - paintEvent() 中创建 QPainter 对象进行绘制

    QPainter 常用操作:
      drawRect / drawEllipse / drawText / drawLine / drawPie / drawPath
      setPen(QPen)     — 画笔（轮廓）
      setBrush(QBrush) — 画刷（填充）
      setFont(QFont)
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        # 饼图数据
        self.data = [
            ("Python", 35, QColor(53, 114, 239)),   # 蓝
            ("JavaScript", 25, QColor(240, 219, 79)), # 黄
            ("Rust", 15, QColor(222, 165, 132)),     # 棕
            ("C++", 12, QColor(200, 100, 100)),      # 红
            ("Go", 8, QColor(102, 204, 255)),        # 青
            ("其他", 5, QColor(180, 180, 180)),       # 灰
        ]
        self.setMinimumSize(300, 250)

    def paintEvent(self, event):
        """核心绘制方法"""
        # 创建 QPainter，this=self 表示在此 widget 上绘制
        painter = QPainter(self)
        # 开启抗锯齿（让文字和边缘更平滑）
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 计算绘制区域
        w = self.width()
        h = self.height()
        side = min(w, h) - 40
        rect = QRectF(
            (w - side) / 2,
            (h - side) / 2,
            side, side
        )

        total = sum(d[1] for d in self.data)
        if total == 0:
            painter.end()
            return

        # 绘制饼图扇形
        start_angle = 90 * 16  # Qt 角度单位是 1/16 度，90 度 = 从顶部开始
        for name, value, color in self.data:
            span_angle = int(value / total * 360 * 16)
            painter.setPen(QPen(Qt.GlobalColor.white, 2))
            painter.setBrush(QBrush(color))
            painter.drawPie(rect, start_angle, span_angle)
            start_angle += span_angle

        painter.end()

    def update_data(self, new_data: list):
        """更新数据"""
        self.data = new_data
        self.update()  # 触发重绘


# ============================================================================
# 自定义绘制 Widget — 实时波形图
# ============================================================================
class WaveformWidget(QWidget):
    """实时波形绘制 — 动态数据可视化"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.data_points = []  # 存储 (x, y) 坐标
        self.max_points = 100
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_data)
        self.timer.start(50)  # 每 50ms 更新一次
        self.setMinimumSize(400, 150)

    def _update_data(self):
        """生成模拟波形数据"""
        # 模拟正弦波 + 随机噪声
        x = len(self.data_points)
        if self.max_points == 0:
            return
        # 使用 sin 函数生成基础波形
        base = 50 + 40 * math.sin(x * 0.3)
        # 添加随机抖动模拟真实数据波动
        noise = random.uniform(-10, 10)
        y = base + noise
        self.data_points.append((x, y))
        if len(self.data_points) > self.max_points:
            self.data_points.pop(0)
        self.update()

    def paintEvent(self, event):
        """绘制波形"""
        if not self.data_points:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        h = self.height()

        # 背景
        painter.fillRect(0, 0, w, h, QColor(30, 30, 30))

        # 绘制网格线
        grid_pen = QPen(QColor(60, 60, 60), 1, Qt.PenStyle.DotLine)
        painter.setPen(grid_pen)
        for i in range(1, 5):
            y = h * i // 5
            painter.drawLine(0, y, w, y)

        # 绘制波形线
        line_pen = QPen(QColor(0, 255, 180), 2)
        painter.setPen(line_pen)

        # 将数据点映射到绘图区域
        pts = self.data_points
        x_min = pts[0][0]
        x_max = pts[-1][0]
        x_range = max(x_max - x_min, 1)

        # 使用 QPainterPath 绘制平滑曲线
        path = QPainterPath()
        for i, (px, py) in enumerate(pts):
            # 将原始坐标映射到 widget 坐标
            wx = (px - x_min) / x_range * (w - 20) + 10
            wy = h - (py / 100.0 * (h - 20) + 10)
            if i == 0:
                path.moveTo(wx, wy)
            else:
                path.lineTo(wx, wy)

        painter.drawPath(path)

        # 渐变填充波形下方区域
        last_x = (pts[-1][0] - x_min) / x_range * (w - 20) + 10
        path.lineTo(last_x, h)
        path.lineTo(10, h)
        path.closeSubpath()

        gradient = QLinearGradient(0, 0, 0, h)
        gradient.setColorAt(0, QColor(0, 255, 180, 80))
        gradient.setColorAt(1, QColor(0, 255, 180, 10))
        painter.fillPath(path, QBrush(gradient))

        painter.end()


# ============================================================================
# QGraphicsView 场景 — 可交互图形
# ============================================================================
class GraphicsScene(QGraphicsScene):
    """
    QGraphicsView / QGraphicsScene 框架:
      - QGraphicsScene: 场景容器（管理所有图元）
      - QGraphicsView: 场景的可视窗口（支持缩放、拖动）
      - QGraphicsItem: 图元（矩形、椭圆、文字等）

    优势:
      - 自动碰撞检测
      - 内置 item 选择和拖拽
      - 支持动画和变换
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSceneRect(-200, -200, 400, 400)

        # 场景背景色
        self.setBackgroundBrush(QBrush(QColor(245, 245, 250)))

        # 添加网格参考线
        grid_pen = QPen(QColor(220, 220, 230), 0.5)
        for i in range(-200, 201, 50):
            self.addLine(i, -200, i, 200, grid_pen)
            self.addLine(-200, i, 200, i, grid_pen)

        # 添加图元
        self._add_rect_item()
        self._add_ellipse_item()
        self._add_text_item()

    def _add_rect_item(self):
        """添加可拖拽矩形"""
        rect = QGraphicsRectItem(-60, -60, 120, 80)
        rect.setPen(QPen(QColor(53, 114, 239), 3))
        rect.setBrush(QBrush(QColor(53, 114, 239, 80)))
        rect.setPos(-100, -80)
        # 设置可移动和可选择
        rect.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        rect.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.addItem(rect)

    def _add_ellipse_item(self):
        """添加可拖拽圆形"""
        ellipse = QGraphicsEllipseItem(-50, -50, 100, 100)
        ellipse.setPen(QPen(QColor(227, 80, 80), 3))
        ellipse.setBrush(QBrush(QColor(227, 80, 80, 80)))
        ellipse.setPos(80, 50)
        ellipse.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        ellipse.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.addItem(ellipse)

    def _add_text_item(self):
        """添加文字图元"""
        text = QGraphicsTextItem("拖拽我！")
        text.setFont(QFont("sans-serif", 14))
        text.setDefaultTextColor(QColor(100, 100, 100))
        text.setPos(-30, -20)
        text.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        text.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.addItem(text)


# ============================================================================
# 主窗口
# ============================================================================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 6: 高级控件与自定义绘制")
        self.resize(900, 650)
        self.setMinimumSize(600, 450)

        # 中心使用 QTabWidget 组织内容
        tabs = QTabWidget()
        self.setCentralWidget(tabs)

        tabs.addTab(self._build_custom_paint_tab(), "自定义绘制")
        tabs.addTab(self._build_graphics_view_tab(), "GraphicsView")
        tabs.addTab(self._build_splitter_tab(), "Splitter & Scroll")

        # --- QDockWidget 演示 ---
        self._setup_dock_widgets()

    # ------------------------------------------------------------------
    # Tab 1: 自定义绘制
    # ------------------------------------------------------------------
    def _build_custom_paint_tab(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)

        # 左侧：饼图
        pie_group = QGroupBox("自定义绘制 — 饼图")
        pie_layout = QVBoxLayout()
        self.pie_chart = PieChartWidget()
        pie_layout.addWidget(self.pie_chart)

        btn_randomize = QPushButton("随机数据")
        btn_randomize.clicked.connect(self._randomize_pie)
        pie_layout.addWidget(btn_randomize)
        pie_group.setLayout(pie_layout)
        layout.addWidget(pie_group)

        # 右侧：实时波形
        wave_group = QGroupBox("自定义绘制 — 实时波形")
        wave_layout = QVBoxLayout()
        self.waveform = WaveformWidget()
        wave_layout.addWidget(self.waveform)
        wave_group.setLayout(wave_layout)
        layout.addWidget(wave_group)

        return widget

    def _randomize_pie(self):
        """随机更新饼图数据"""
        names = ["Python", "JavaScript", "Rust", "C++", "Go", "其他"]
        values = [random.randint(5, 40) for _ in range(6)]
        colors = [
            QColor(random.randint(50, 200), random.randint(50, 200), random.randint(100, 255))
            for _ in range(6)
        ]
        new_data = list(zip(names, values, colors))
        self.pie_chart.update_data(new_data)

    # ------------------------------------------------------------------
    # Tab 2: QGraphicsView
    # ------------------------------------------------------------------
    def _build_graphics_view_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        scene = GraphicsScene()

        view = QGraphicsView(scene)
        # 支持拖拽平移
        view.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        # 支持滚轮缩放
        view.setRenderHint(QPainter.RenderHint.Antialiasing)
        layout.addWidget(view)

        hint = QLabel("💡 鼠标滚轮缩放 | 拖拽图元 | 右键拖拽平移视图")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)

        return widget

    # ------------------------------------------------------------------
    # Tab 3: Splitter + ScrollArea
    # ------------------------------------------------------------------
    def _build_splitter_tab(self):
        """QSplitter 和 QScrollArea 演示"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # QSplitter: 可拖拽的分割容器
        splitter = QSplitter(Qt.Orientation.Vertical)
        layout.addWidget(splitter)

        # --- 上半: QScrollArea ---
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        # 在 ScrollArea 内放置一个很大的内容
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        for i in range(1, 26):
            scroll_layout.addWidget(QPushButton(f"按钮 {i} - 滚动查看我"))
        scroll.setWidget(scroll_content)
        splitter.addWidget(scroll)

        # --- 下半: QTextEdit ---
        text_edit = QTextEdit()
        text_edit.setPlaceholderText("这是 QSplitter 的下半部分。\n拖动中间的分割条调整大小...")
        splitter.addWidget(text_edit)

        splitter.setSizes([200, 200])

        hint = QLabel("💡 拖动中间分割条调整上下区域大小")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)

        return widget

    # ------------------------------------------------------------------
    # QDockWidget
    # ------------------------------------------------------------------
    def _setup_dock_widgets(self):
        """
        QDockWidget: 可停靠/浮动面板
          - 可以拖拽到窗口四边停靠
          - 可以拖出变为独立浮动窗口
          - 通过 addDockWidget(area, dock) 添加
        """
        # 左侧停靠：工具列表
        left_dock = QDockWidget("工具面板", self)
        left_dock.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea |
            Qt.DockWidgetArea.RightDockWidgetArea
        )
        list_widget = QListWidget()
        list_widget.addItems(["新建项目", "打开文件", "保存", "导出", "设置"])
        left_dock.setWidget(list_widget)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, left_dock)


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
# 1. QTabWidget — 多页标签容器，addTab(widget, name)
# 2. QDockWidget — 可停靠/浮动面板，addDockWidget(area, dock)
# 3. QSplitter — 可拖拽分割条，setSizes() 设置初始比例
# 4. QScrollArea — 滚动区域容器，setWidgetResizable(True)
# 5. 自定义绘制 — 重写 paintEvent(event)，使用 QPainter
# 6. QPainter — drawPie/drawRect/drawEllipse/drawText/drawPath
# 7. QGraphicsView + QGraphicsScene — 2D 图形框架，支持交互
# 8. QGraphicsItem — 图元，设置 ItemIsMovable/ItemIsSelectable
# 9. QTimer — 定时器触发 update() 实现动画
# 10. QPainterPath — 复杂路径绘制（曲线、填充区域）
