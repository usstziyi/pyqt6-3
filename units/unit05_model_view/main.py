#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 5: Model/View 架构
================================
学习目标:
  1. 理解 Qt Model/View 架构的设计思想
  2. 使用内置 Model: QStandardItemModel, QFileSystemModel
  3. 实现自定义 Model (QAbstractTableModel)
  4. 掌握 QTableView / QListView / QTreeView
  5. 理解 Delegate（委托）概念

参考:
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtcore/qabstractitemmodel.html
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtwidgets/qtableview.html
  https://doc.qt.io/qt-6/model-view-programming.html

Model/View 核心概念:
  Model    — 数据层，存储和提供数据
  View     — 展示层，从 Model 获取数据显示
  Delegate — 编辑层，控制数据的编辑方式

  分离的好处：同一份数据可以用不同 View 展示（表格/列表/树形），
  数据变更自动通知所有关联 View 刷新。
"""

import sys
import os
import random
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTableView, QListView, QTreeView,
    QGroupBox, QSplitter, QHeaderView, QAbstractItemView,
    QMessageBox, QTabWidget,
)
from PyQt6.QtCore import (
    Qt, QAbstractTableModel, QModelIndex, pyqtSignal,
    QSortFilterProxyModel,
)
from PyQt6.QtGui import QColor, QBrush


# ============================================================================
# 自定义数据模型: 任务表模型
# ============================================================================
class TaskModel(QAbstractTableModel):
    """
    自定义 QAbstractTableModel 子类。

    必须实现的方法:
      rowCount(parent=QModelIndex())  — 行数
      columnCount(parent=QModelIndex()) — 列数
      data(index, role=DisplayRole)    — 获取数据
      headerData(section, orientation, role) — 表头数据

    修改数据的可选方法:
      setData(index, value, role)      — 设置数据
      flags(index)                     — 返回 item 标志（可编辑等）
      insertRows / removeRows          — 增删行

    数据变更时调用:
      self.beginInsertRows / self.endInsertRows
      self.dataChanged.emit
      这些方法通知 View 刷新
    """

    HEADERS = ["ID", "任务名称", "优先级", "状态", "截止日期", "进度%"]

    def __init__(self, parent=None):
        super().__init__(parent)
        # 内部数据存储：list of dicts
        self._tasks = []
        self._next_id = 1

    # ------------------------------------------------------------------
    # 必须实现的方法
    # ------------------------------------------------------------------
    def rowCount(self, parent=QModelIndex()):
        """返回行数"""
        return len(self._tasks)

    def columnCount(self, parent=QModelIndex()):
        """返回列数"""
        return len(self.HEADERS)

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        """
        核心方法：View 通过此方法获取每个单元格的数据。

        role 参数决定需要什么类型的数据:
          DisplayRole — 显示的文本
          TextAlignmentRole — 对齐方式
          BackgroundRole — 背景色
          ForegroundRole — 前景色（文字颜色）
          FontRole — 字体
          ToolTipRole — 提示文字
          CheckStateRole — 勾选状态
        """
        if not index.isValid():
            return None

        row = index.row()
        col = index.column()
        task = self._tasks[row]

        if role == Qt.ItemDataRole.DisplayRole:
            # 显示角色：返回文本
            return self._get_display_value(task, col)

        elif role == Qt.ItemDataRole.TextAlignmentRole:
            # 数字列居中
            if col == 0:  # ID
                return Qt.AlignmentFlag.AlignCenter
            return Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft

        elif role == Qt.ItemDataRole.BackgroundRole:
            # 根据优先级设置行背景色
            if task["priority"] == "高":
                return QBrush(QColor(255, 230, 230))  # 浅红
            elif task["priority"] == "低":
                return QBrush(QColor(230, 255, 230))  # 浅绿
            return None  # 默认背景

        elif role == Qt.ItemDataRole.ForegroundRole:
            # 已完成的任务用灰色文字
            if task["status"] == "已完成":
                return QBrush(QColor(150, 150, 150))

        elif role == Qt.ItemDataRole.ToolTipRole:
            return f"ID: {task['id']}\n名称: {task['name']}\n截止: {task['deadline']}"

        return None

    def headerData(self, section: int, orientation: Qt.Orientation, role=Qt.ItemDataRole.DisplayRole):
        """返回水平/垂直表头数据"""
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.HEADERS[section]
        return None

    # ------------------------------------------------------------------
    # 辅助方法
    # ------------------------------------------------------------------
    def _get_display_value(self, task: dict, col: int):
        """根据列索引获取任务的显示值"""
        mapping = {
            0: str(task["id"]),
            1: task["name"],
            2: task["priority"],
            3: task["status"],
            4: task["deadline"],
            5: f"{task['progress']}%",
        }
        return mapping.get(col, "")

    # ------------------------------------------------------------------
    # 增删改操作
    # ------------------------------------------------------------------
    def add_task(self, name: str, priority: str, deadline: str, progress: int = 0):
        """添加新任务 — 通知 View 数据变更"""
        row = len(self._tasks)
        # beginInsertRows / endInsertRows 是必须的!!
        # 它们告诉 View "我要插入行了"，View 会做动画/布局调整
        self.beginInsertRows(QModelIndex(), row, row)
        self._tasks.append({
            "id": self._next_id,
            "name": name,
            "priority": priority,
            "status": "进行中",
            "deadline": deadline,
            "progress": progress,
        })
        self._next_id += 1
        self.endInsertRows()

    def remove_task(self, row: int):
        """删除任务"""
        if 0 <= row < len(self._tasks):
            self.beginRemoveRows(QModelIndex(), row, row)
            del self._tasks[row]
            self.endRemoveRows()

    def update_progress(self, row: int, progress: int):
        """更新进度 — 通知 View 数据变更"""
        if 0 <= row < len(self._tasks):
            self._tasks[row]["progress"] = progress
            if progress >= 100:
                self._tasks[row]["status"] = "已完成"
            # 获取该行所有列的索引范围
            top_left = self.index(row, 5)   # 进度列
            bottom_right = self.index(row, 3)  # 状态列
            self.dataChanged.emit(top_left, bottom_right)

    # ------------------------------------------------------------------
    # 支持编辑（可选）
    # ------------------------------------------------------------------
    def flags(self, index: QModelIndex):
        """返回 item 的标志"""
        default_flags = super().flags(index)
        if index.column() == 1:  # 只有任务名称可编辑
            return default_flags | Qt.ItemFlag.ItemIsEditable
        return default_flags

    def setData(self, index: QModelIndex, value, role=Qt.ItemDataRole.EditRole):
        """编辑数据时的回调"""
        if role == Qt.ItemDataRole.EditRole and index.column() == 1:
            self._tasks[index.row()]["name"] = str(value)
            self.dataChanged.emit(index, index)
            return True
        return False


# ============================================================================
# 主窗口
# ============================================================================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 5: Model/View 架构")
        self.resize(850, 600)
        self.setMinimumSize(600, 400)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # 使用 QSplitter 分割上下区域（可拖动调整）
        # 上半部分：演示区域（QTabWidget 放置多种 View）
        # 下半部分：操作按钮
        splitter = QSplitter(Qt.Orientation.Vertical)
        layout.addWidget(splitter)

        # --- 上半：Tab 切换不同 View ---
        tabs = QTabWidget()
        splitter.addWidget(tabs)

        # Tab 1: QTableView（表格视图）— 最常用
        self.table_view = QTableView()
        self.table_view.setAlternatingRowColors(True)   # 交替行颜色
        self.table_view.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows  # 选中整行
        )
        self.table_view.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection  # 单选
        )
        # 表头自适应：拉伸最后一列填满剩余空间
        header = self.table_view.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)

        tabs.addTab(self.table_view, "QTableView 表格视图")

        # Tab 2: QListView（列表视图）
        self.list_view = QListView()
        self.list_view.setAlternatingRowColors(True)
        tabs.addTab(self.list_view, "QListView 列表视图")

        # Tab 3: QTreeView（树形视图）- 文件系统示例
        self.tree_view = QTreeView()
        self.tree_view.setAlternatingRowColors(True)
        tabs.addTab(self.tree_view, "QTreeView 文件系统")

        # --- 下半：操作按钮 ---
        button_panel = QWidget()
        button_layout = QVBoxLayout(button_panel)
        btn_row1 = QHBoxLayout()

        btn_add = QPushButton("添加随机任务")
        btn_add.clicked.connect(self.add_random_task)
        btn_row1.addWidget(btn_add)

        btn_remove = QPushButton("删除选中任务")
        btn_remove.clicked.connect(self.remove_selected_task)
        btn_row1.addWidget(btn_remove)

        btn_progress = QPushButton("随机更新进度")
        btn_progress.clicked.connect(self.random_update_progress)
        btn_row1.addWidget(btn_progress)
        button_layout.addLayout(btn_row1)

        btn_row2 = QHBoxLayout()
        btn_sort = QPushButton("按名称排序")
        btn_sort.clicked.connect(self.sort_by_name)
        btn_row2.addWidget(btn_sort)

        btn_reset_sort = QPushButton("重置排序")
        btn_reset_sort.clicked.connect(self.reset_sort)
        btn_row2.addWidget(btn_reset_sort)

        self.info_label = QLabel("就绪")
        btn_row2.addWidget(self.info_label)
        btn_row2.addStretch()
        button_layout.addLayout(btn_row2)

        splitter.addWidget(button_panel)
        splitter.setSizes([400, 150])

        # 初始化数据
        self._init_models()

    def _init_models(self):
        """初始化所有 Model 和 View 的绑定"""

        # --- TaskModel (表格/列表) ---
        self.task_model = TaskModel(self)

        # 预置一些示例数据
        sample_tasks = [
            ("学习 PyQt6 Model/View", "高", "2026-05-20", 30),
            ("完成项目文档", "中", "2026-05-25", 0),
            ("代码审查", "低", "2026-05-18", 80),
            ("部署测试环境", "高", "2026-05-22", 50),
            ("周报汇总", "低", "2026-05-17", 0),
        ]
        for name, priority, deadline, progress in sample_tasks:
            self.task_model.add_task(name, priority, deadline, progress)

        # QSortFilterProxyModel: 代理模式，可在不修改原 Model 的前提下排序/过滤
        self.proxy_model = QSortFilterProxyModel(self)
        self.proxy_model.setSourceModel(self.task_model)

        # View 绑定的是 ProxyModel（通过 Proxy 间接访问 TaskModel）
        self.table_view.setModel(self.proxy_model)
        self.list_view.setModel(self.proxy_model)

        # --- QTreeView: 文件系统模型 ---
        # QFileSystemModel: Qt 内置的文件系统 Model
        # 自动监控文件变更，无需手动刷新
        # if hasattr 检查 QFileSystemModel 是否存在
        try:
            from PyQt6.QtGui import QFileSystemModel
            self.fs_model = QFileSystemModel()
            self.fs_model.setRootPath(os.path.expanduser("~"))
            self.tree_view.setModel(self.fs_model)
            # 设置根路径（展开到用户目录）
            root_index = self.fs_model.index(os.path.expanduser("~"))
            self.tree_view.setRootIndex(root_index)
            # 只显示前几个列（名称、大小、类型、修改时间）
            for col in range(1, self.fs_model.columnCount()):
                if col > 3:
                    self.tree_view.hideColumn(col)
        except ImportError:
            self.tree_view.setModel(None)

    # ------------------------------------------------------------------
    # 按钮操作
    # ------------------------------------------------------------------
    def add_random_task(self):
        """添加随机任务"""
        names = ["编写单元测试", "修复 Bug", "代码重构", "性能优化", "需求评审",
                 "UI 调整", "接口联调", "数据迁移", "安全审计", "日志分析"]
        priorities = ["高", "中", "低"]
        name = random.choice(names)
        priority = random.choice(priorities)
        deadline = (datetime.now() + timedelta(days=random.randint(1, 30))).strftime("%Y-%m-%d")

        self.task_model.add_task(name, priority, deadline)
        self.info_label.setText(f"已添加: {name}")

    def remove_selected_task(self):
        """删除选中的任务"""
        # 获取当前选中的行
        indexes = self.table_view.selectionModel().selectedRows()
        if indexes:
            # 注意：这里的 index 来自 ProxyModel，需要映射到源 Model
            proxy_index = indexes[0]
            source_index = self.proxy_model.mapToSource(proxy_index)
            row = source_index.row()
            task_name = self.task_model._tasks[row]["name"]
            self.task_model.remove_task(row)
            self.info_label.setText(f"已删除: {task_name}")
        else:
            QMessageBox.information(self, "提示", "请先在表格中选择一行")

    def random_update_progress(self):
        """随机更新一条任务的进度"""
        if self.task_model.rowCount() > 0:
            row = random.randint(0, self.task_model.rowCount() - 1)
            progress = min(100, self.task_model._tasks[row]["progress"] + random.randint(10, 40))
            self.task_model.update_progress(row, progress)
            self.info_label.setText(f"已更新进度到 {progress}%")

    def sort_by_name(self):
        """按名称排序"""
        self.proxy_model.setSortRole(Qt.ItemDataRole.DisplayRole)
        self.proxy_model.sort(1, Qt.SortOrder.AscendingOrder)  # 第1列=名称
        self.info_label.setText("已按名称排序")

    def reset_sort(self):
        """重置排序（恢复原始顺序）"""
        self.proxy_model.sort(-1)  # -1 = 不排序
        self.info_label.setText("已重置排序")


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
# 1. Model/View/Delegate 三层分离 — Qt 最核心的架构设计
# 2. QAbstractTableModel — 自定义表格模型，至少实现 rowCount/columnCount/data
# 3. beginInsertRows/endInsertRows — 通知 View 数据已变化
# 4. dataChanged.emit — 数据修改后通知 View 刷新
# 5. QSortFilterProxyModel — 代理模式，排序和过滤不改原模型
# 6. Qt.ItemDataRole — DisplayRole/BackgroundRole/ForegroundRole 等控制显示
# 7. QFileSystemModel — 内置文件系统模型，自动监控文件变化
# 8. QTableView/QListView/QTreeView — 同一 Model 可用不同 View 展示
# 9. selectionModel().selectedRows() — 获取用户选中行
# 10. setData() + flags() — 实现可编辑的 Model
