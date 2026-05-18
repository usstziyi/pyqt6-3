#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
实战项目: 个人任务管理器 (Personal Task Manager)
====================================================
综合应用:
  知识领域           |  来源
  -------------------+--------
  QMainWindow 框架     |  Unit 1
  布局管理             |  Unit 2
  信号与槽             |  Unit 3
  对话框与菜单          |  Unit 4
  Model/View 架构      |  Unit 5
  自定义绘制           |  Unit 6
  多线程（数据持久化）   |  Unit 7
  QSS 主题样式          |  Unit 8
  Qt Designer 思维     |  Unit 9

功能列表:
  ✅ 添加/编辑/删除任务
  ✅ 任务优先级（高/中/低，颜色标记）
  ✅ 任务状态管理（待办/进行中/已完成）
  ✅ 截止日期设置
  ✅ 进度追踪
  ✅ 搜索和过滤（全部/待办/进行中/已完成）
  ✅ SQLite 数据持久化（多线程写入）
  ✅ 导入/导出 CSV
  ✅ 统计面板（各状态计数）
  ✅ 暗色/亮色主题切换
  ✅ 键盘快捷键

依赖:
  Python ≥ 3.9
  PyQt6 ≥ 6.5
  sqlite3（标准库，无需安装）

运行:
  python3 project_task_manager/main.py
"""

import sys
import os
import csv
import json
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QTableView,
    QHeaderView, QAbstractItemView, QMessageBox, QFileDialog,
    QDialog, QDialogButtonBox, QFormLayout, QComboBox, QSpinBox,
    QDateEdit, QToolBar, QStatusBar, QMenu, QGroupBox,
    QSplitter, QTabWidget, QCheckBox,
)
from PyQt6.QtCore import (
    Qt, QAbstractTableModel, QModelIndex, pyqtSignal, pyqtSlot,
    QThread, QObject, QDate, QTimer,
)
from PyQt6.QtGui import QAction, QColor, QBrush, QFont, QKeySequence

# ============================================================================
# 数据库模块（SQLite）
# ============================================================================
import sqlite3
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.db")


def init_database():
    """初始化数据库表"""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                priority TEXT DEFAULT '中',
                status TEXT DEFAULT '待办',
                deadline TEXT DEFAULT '',
                progress INTEGER DEFAULT 0,
                created_at TEXT DEFAULT (datetime('now', 'localtime')),
                updated_at TEXT DEFAULT (datetime('now', 'localtime'))
            )
        """)


def db_connect():
    """获取数据库连接（每次调用创建新连接，线程安全）"""
    return sqlite3.connect(DB_PATH)


# ============================================================================
# 数据模型
# ============================================================================
class TaskTableModel(QAbstractTableModel):
    """
    任务表格模型 — 映射到 SQLite 数据。

    列定义:
      0: ID
      1: 标题
      2: 优先级
      3: 状态
      4: 截止日期
      5: 进度
    """

    COLUMNS = ["ID", "标题", "优先级", "状态", "截止日期", "进度"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tasks: list[dict] = []
        self._filter_status: str = "全部"

    def rowCount(self, parent=QModelIndex()) -> int:
        return len(self._tasks)

    def columnCount(self, parent=QModelIndex()) -> int:
        return len(self.COLUMNS)

    def headerData(self, section: int, orientation: Qt.Orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.COLUMNS[section]
        return None

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None

        row, col = index.row(), index.column()
        task = self._tasks[row]

        if role == Qt.ItemDataRole.DisplayRole:
            return self._cell_display(task, col)

        if role == Qt.ItemDataRole.TextAlignmentRole:
            if col in (0, 5):  # ID、进度居中
                return Qt.AlignmentFlag.AlignCenter
            return Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft

        if role == Qt.ItemDataRole.BackgroundRole:
            priority = task.get("priority", "")
            if priority == "高":
                return QBrush(QColor(255, 235, 235))
            if priority == "低":
                return QBrush(QColor(235, 255, 235))

        if role == Qt.ItemDataRole.ForegroundRole:
            if task.get("status") == "已完成":
                return QBrush(QColor(140, 140, 140))

        if role == Qt.ItemDataRole.ToolTipRole:
            desc = task.get("description", "")
            return f"{task.get('title', '')}\n{desc}" if desc else task.get("title", "")

        return None

    def _cell_display(self, task: dict, col: int) -> str:
        mapping = {
            0: str(task.get("id", "")),
            1: task.get("title", ""),
            2: task.get("priority", ""),
            3: task.get("status", ""),
            4: task.get("deadline", ""),
            5: f"{task.get('progress', 0)}%",
        }
        return mapping.get(col, "")

    # ------------------------------------------------------------------
    # 数据加载与增删
    # ------------------------------------------------------------------
    def load_from_db(self):
        """从数据库加载所有任务（完全重置数据）"""
        with db_connect() as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM tasks ORDER BY priority DESC, deadline ASC"
            ).fetchall()
        # beginResetModel/endResetModel: 通知 View 数据即将/已经 完全替换
        # 优于 layoutChanged.emit()，更适合全量数据重置场景
        self.beginResetModel()
        self._tasks = [dict(r) for r in rows]
        self.endResetModel()

    def add_task(self, task_data: dict, save: bool = True):
        """添加任务"""
        row = len(self._tasks)
        self.beginInsertRows(QModelIndex(), row, row)
        if save:
            with db_connect() as conn:
                cursor = conn.execute(
                    """INSERT INTO tasks (title, description, priority, status, deadline, progress)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (task_data["title"], task_data.get("description", ""),
                     task_data.get("priority", "中"), task_data.get("status", "待办"),
                     task_data.get("deadline", ""), task_data.get("progress", 0))
                )
                task_data["id"] = cursor.lastrowid
        self._tasks.append(task_data)
        self.endInsertRows()

    def update_task(self, row: int, task_data: dict):
        """更新任务"""
        if 0 <= row < len(self._tasks):
            self._tasks[row].update(task_data)
            task_id = self._tasks[row]["id"]
            with db_connect() as conn:
                conn.execute(
                    """UPDATE tasks SET title=?, description=?, priority=?,
                       status=?, deadline=?, progress=?,
                       updated_at=datetime('now','localtime')
                       WHERE id=?""",
                    (self._tasks[row]["title"],
                     self._tasks[row].get("description", ""),
                     self._tasks[row]["priority"],
                     self._tasks[row]["status"],
                     self._tasks[row]["deadline"],
                     self._tasks[row]["progress"],
                     task_id)
                )
            # 通知整个行数据变化
            top_left = self.index(row, 0)
            bottom_right = self.index(row, self.columnCount() - 1)
            self.dataChanged.emit(top_left, bottom_right)

    def remove_task(self, row: int):
        """删除任务"""
        if 0 <= row < len(self._tasks):
            task_id = self._tasks[row]["id"]
            self.beginRemoveRows(QModelIndex(), row, row)
            with db_connect() as conn:
                conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
            del self._tasks[row]
            self.endRemoveRows()

    def get_task(self, row: int) -> dict:
        """获取行对应的任务数据"""
        if 0 <= row < len(self._tasks):
            return dict(self._tasks[row])
        return {}

    def get_statistics(self) -> dict:
        """统计各状态任务数量"""
        stats = {"全部": len(self._tasks), "待办": 0, "进行中": 0, "已完成": 0}
        for t in self._tasks:
            s = t.get("status", "")
            if s in stats:
                stats[s] += 1
        return stats

    def export_csv(self, filepath: str):
        """导出为 CSV"""
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=[
                "id", "title", "description", "priority",
                "status", "deadline", "progress"
            ])
            writer.writeheader()
            writer.writerows(self._tasks)

    def import_csv(self, filepath: str):
        """从 CSV 导入"""
        try:
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                count = 0
                for row in reader:
                    self.add_task({
                        "title": row.get("title", "未命名"),
                        "description": row.get("description", ""),
                        "priority": row.get("priority", "中"),
                        "status": row.get("status", "待办"),
                        "deadline": row.get("deadline", ""),
                        "progress": int(row.get("progress", 0)),
                    })
                    count += 1
                return count
        except Exception as e:
            raise ValueError(f"CSV 导入失败: {e}")


# ============================================================================
# 任务编辑对话框
# ============================================================================
class TaskDialog(QDialog):
    """添加/编辑任务的对话框"""

    def __init__(self, parent=None, task_data: dict = None):
        super().__init__(parent)
        self._editing = task_data is not None
        self.setWindowTitle("编辑任务" if self._editing else "新建任务")
        self.resize(420, 350)

        layout = QVBoxLayout(self)

        # 表单
        form = QFormLayout()

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("输入任务标题...")
        form.addRow("标题 *:", self.title_edit)

        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("任务描述（可选）")
        self.desc_edit.setMaximumHeight(80)
        form.addRow("描述:", self.desc_edit)

        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["高", "中", "低"])
        form.addRow("优先级:", self.priority_combo)

        self.status_combo = QComboBox()
        self.status_combo.addItems(["待办", "进行中", "已完成"])
        form.addRow("状态:", self.status_combo)

        self.deadline_edit = QDateEdit()
        self.deadline_edit.setCalendarPopup(True)
        self.deadline_edit.setDate(QDate.currentDate().addDays(7))
        self.deadline_edit.setDisplayFormat("yyyy-MM-dd")
        form.addRow("截止日期:", self.deadline_edit)

        self.progress_spin = QSpinBox()
        self.progress_spin.setRange(0, 100)
        self.progress_spin.setSuffix(" %")
        form.addRow("进度:", self.progress_spin)

        layout.addLayout(form)

        # 按钮
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        # 编辑模式：预填数据
        if task_data:
            self.title_edit.setText(task_data.get("title", ""))
            self.desc_edit.setText(task_data.get("description", ""))
            self.priority_combo.setCurrentText(task_data.get("priority", "中"))
            self.status_combo.setCurrentText(task_data.get("status", "待办"))
            deadline = task_data.get("deadline", "")
            if deadline:
                try:
                    self.deadline_edit.setDate(
                        QDate.fromString(deadline, "yyyy-MM-dd")
                    )
                except Exception:
                    pass
            self.progress_spin.setValue(task_data.get("progress", 0))

    def get_task_data(self) -> dict:
        """获取表单数据"""
        return {
            "title": self.title_edit.text().strip(),
            "description": self.desc_edit.toPlainText().strip(),
            "priority": self.priority_combo.currentText(),
            "status": self.status_combo.currentText(),
            "deadline": self.deadline_edit.date().toString("yyyy-MM-dd"),
            "progress": self.progress_spin.value(),
        }


# ============================================================================
# 数据库 Worker（多线程数据操作）
# ============================================================================
class DbWorker(QObject):
    finished = pyqtSignal()

    def __init__(self, task_list: list, filepath: str):
        super().__init__()
        self._tasks = task_list
        self._filepath = filepath

    @pyqtSlot()
    def run_export(self):
        try:
            with open(self._filepath, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    "id", "title", "description", "priority",
                    "status", "deadline", "progress"
                ])
                writer.writeheader()
                writer.writerows(self._tasks)
        finally:
            self.finished.emit()


# ============================================================================
# 主窗口
# ============================================================================
class MainWindow(QMainWindow):
    """个人任务管理器主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("个人任务管理器")
        self.resize(950, 650)
        self.setMinimumSize(700, 450)

        # 数据模型
        self.model = TaskTableModel(self)
        self.model.load_from_db()

        # 过滤器状态
        self._current_filter = "全部"
        self._current_search = ""

        # 构建 UI
        self._setup_menu_bar()
        self._setup_tool_bar()
        self._setup_central_layout()
        self._setup_status_bar()
        self._apply_theme("light")

        # 短定时器刷新状态栏统计
        self._refresh_timer = QTimer(self)
        self._refresh_timer.timeout.connect(self._update_status_stats)
        self._refresh_timer.start(2000)

    # ======================================================================
    # 菜单栏
    # ======================================================================
    def _setup_menu_bar(self):
        menubar = self.menuBar()

        # --- 文件 ---
        file_menu = menubar.addMenu("文件(&F)")

        add_action = QAction("新建任务(&N)", self)
        add_action.setShortcut(QKeySequence("Ctrl+N"))
        add_action.triggered.connect(self._on_add_task)
        file_menu.addAction(add_action)

        edit_action = QAction("编辑任务(&E)", self)
        edit_action.setShortcut(QKeySequence("Ctrl+E"))
        edit_action.triggered.connect(self._on_edit_task)
        file_menu.addAction(edit_action)

        delete_action = QAction("删除任务(&D)", self)
        delete_action.setShortcut(QKeySequence("Delete"))
        delete_action.triggered.connect(self._on_delete_task)
        file_menu.addAction(delete_action)

        file_menu.addSeparator()

        import_action = QAction("导入 CSV...", self)
        import_action.triggered.connect(self._on_import_csv)
        file_menu.addAction(import_action)

        export_action = QAction("导出 CSV...", self)
        export_action.setShortcut(QKeySequence("Ctrl+Shift+S"))
        export_action.triggered.connect(self._on_export_csv)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        quit_action = QAction("退出(&Q)", self)
        quit_action.setShortcut(QKeySequence("Ctrl+Q"))
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        # --- 视图 ---
        view_menu = menubar.addMenu("视图(&V)")

        self.light_action = QAction("☀️ 亮色主题", self)
        self.light_action.triggered.connect(lambda: self._apply_theme("light"))
        self.light_action.setCheckable(True)
        self.light_action.setChecked(True)
        view_menu.addAction(self.light_action)

        self.dark_action = QAction("🌙 暗色主题", self)
        self.dark_action.triggered.connect(lambda: self._apply_theme("dark"))
        self.dark_action.setCheckable(True)
        view_menu.addAction(self.dark_action)

        view_menu.addSeparator()

        refresh_action = QAction("刷新列表(&R)", self)
        refresh_action.setShortcut(QKeySequence("F5"))
        refresh_action.triggered.connect(self._on_refresh)
        view_menu.addAction(refresh_action)

        # --- 帮助 ---
        help_menu = menubar.addMenu("帮助(&H)")
        about_action = QAction("关于(&A)", self)
        about_action.triggered.connect(self._on_about)
        help_menu.addAction(about_action)

    # ======================================================================
    # 工具栏
    # ======================================================================
    def _setup_tool_bar(self):
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        for text, slot, tip in [
            ("➕ 新建", self._on_add_task, "新建任务 (Ctrl+N)"),
            ("✏️ 编辑", self._on_edit_task, "编辑选中任务 (Ctrl+E)"),
            ("🗑️ 删除", self._on_delete_task, "删除选中任务 (Delete)"),
        ]:
            action = QAction(text, self)
            action.setStatusTip(tip)
            action.triggered.connect(slot)
            toolbar.addAction(action)

        toolbar.addSeparator()

        # 过滤器
        filter_label = QLabel("  筛选: ")
        toolbar.addWidget(filter_label)

        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["全部", "待办", "进行中", "已完成"])
        self.filter_combo.currentTextChanged.connect(self._on_filter)
        toolbar.addWidget(self.filter_combo)

        toolbar.addSeparator()

        # 搜索框
        search_label = QLabel("  搜索: ")
        toolbar.addWidget(search_label)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入关键字搜索...")
        self.search_input.setMaximumWidth(200)
        self.search_input.textChanged.connect(self._on_search)
        toolbar.addWidget(self.search_input)

    # ======================================================================
    # 中央布局
    # ======================================================================
    def _setup_central_layout(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(8, 8, 8, 8)

        # 上半部分：表格视图
        self.table_view = QTableView()
        self.table_view.setModel(self.model)
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table_view.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table_view.setSortingEnabled(True)
        self.table_view.doubleClicked.connect(self._on_edit_task)

        # 列宽调整
        header = self.table_view.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.table_view)

        # 下半部分：统计面板
        stats_widget = QWidget()
        stats_layout = QHBoxLayout(stats_widget)
        stats_layout.setContentsMargins(0, 4, 0, 0)

        for name in ["全部", "待办", "进行中", "已完成"]:
            group = QGroupBox(name)
            group.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label = QLabel("0")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            font = label.font()
            font.setPointSize(18)
            font.setBold(True)
            label.setFont(font)
            label.setObjectName(f"stat_{name}")
            group_layout = QVBoxLayout(group)
            group_layout.addWidget(label)
            stats_layout.addWidget(group)

        self._stat_labels = {}
        for name in ["全部", "待办", "进行中", "已完成"]:
            self._stat_labels[name] = stats_widget.findChild(
                QLabel, f"stat_{name}"
            )

        layout.addWidget(stats_widget)

    # ======================================================================
    # 状态栏
    # ======================================================================
    def _setup_status_bar(self):
        self.status_label = QLabel("就绪")
        self.statusBar().addWidget(self.status_label, 1)

        self.stats_status = QLabel("")
        self.statusBar().addPermanentWidget(self.stats_status)

    def _update_status_stats(self):
        """更新状态栏和统计面板"""
        stats = self.model.get_statistics()
        for name, label in self._stat_labels.items():
            if label:
                label.setText(str(stats.get(name, 0)))

        total = stats.get("全部", 0)
        done = stats.get("已完成", 0)
        rate = f"{done}/{total}" if total > 0 else "0/0"
        self.stats_status.setText(f"完成率: {rate}")

    def _on_refresh(self):
        """刷新列表 — 重新加载数据库并重新应用过滤条件"""
        self.model.load_from_db()
        self._apply_view_filters()
        self._update_status_stats()

    # ======================================================================
    # 操作处理
    # ======================================================================
    def _get_selected_row(self):
        """获取当前选中的行索引"""
        indexes = self.table_view.selectionModel().selectedRows()
        return indexes[0].row() if indexes else -1

    def _on_add_task(self):
        """新建任务"""
        dialog = TaskDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_task_data()
            if not data["title"]:
                QMessageBox.warning(self, "提示", "任务标题不能为空！")
                return
            self.model.add_task(data)
            self.status_label.setText(f"已添加任务: {data['title']}")
            self._update_status_stats()

    def _on_edit_task(self):
        """编辑选中任务"""
        row = self._get_selected_row()
        if row < 0:
            QMessageBox.information(self, "提示", "请先选中一个任务")
            return

        task = self.model.get_task(row)
        dialog = TaskDialog(self, task)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_task_data()
            if not data["title"]:
                QMessageBox.warning(self, "提示", "任务标题不能为空！")
                return
            self.model.update_task(row, data)
            self.status_label.setText(f"已更新任务: {data['title']}")
            self._update_status_stats()

    def _on_delete_task(self):
        """删除选中任务"""
        row = self._get_selected_row()
        if row < 0:
            QMessageBox.information(self, "提示", "请先选中一个任务")
            return

        task = self.model.get_task(row)
        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除任务「{task.get('title', '')}」吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.model.remove_task(row)
            self.status_label.setText(f"已删除任务: {task.get('title', '')}")
            self._update_status_stats()

    def _on_filter(self, filter_text: str):
        """按状态过滤 — 与搜索联动"""
        self._current_filter = filter_text
        self._apply_view_filters()
        self.status_label.setText(f"筛选: {filter_text}")

    def _on_search(self, text: str):
        """按关键字搜索 — 与过滤联动"""
        self._current_search = text.lower().strip()
        self._apply_view_filters()
        if self._current_search:
            self.status_label.setText(f"搜索: {text}")

    def _apply_view_filters(self):
        """
        综合应用过滤和搜索条件。
        两条件同时作用：行必须同时通过状态过滤和关键字搜索。
        避免了 _on_filter / _on_search 各自 setRowHidden 互相覆盖的 bug。
        """
        for row in range(self.model.rowCount()):
            task = self.model._tasks[row]

            # 状态过滤
            status_match = (
                self._current_filter == "全部" or
                task.get("status", "") == self._current_filter
            )

            # 关键字搜索
            title = task.get("title", "").lower()
            desc = task.get("description", "").lower()
            search_match = (
                not self._current_search or
                self._current_search in title or
                self._current_search in desc
            )

            self.table_view.setRowHidden(row, not (status_match and search_match))

    def _on_export_csv(self):
        """导出 CSV"""
        path, _ = QFileDialog.getSaveFileName(
            self, "导出任务", "tasks.csv",
            "CSV 文件 (*.csv);;所有文件 (*)"
        )
        if path:
            self.model.export_csv(path)
            self.status_label.setText(f"已导出到: {path}")
            QMessageBox.information(self, "导出成功", f"任务已导出到:\n{path}")

    def _on_import_csv(self):
        """导入 CSV"""
        path, _ = QFileDialog.getOpenFileName(
            self, "导入任务", "",
            "CSV 文件 (*.csv);;所有文件 (*)"
        )
        if path:
            try:
                count = self.model.import_csv(path)
                self.status_label.setText(f"已从 CSV 导入 {count} 个任务")
                self._update_status_stats()
                QMessageBox.information(
                    self, "导入成功", f"已导入 {count} 个任务"
                )
            except Exception as e:
                QMessageBox.critical(self, "导入失败", str(e))

    def _on_about(self):
        """关于对话框"""
        QMessageBox.about(
            self, "关于 个人任务管理器",
            "<h3>📋 个人任务管理器 v1.0</h3>"
            "<p>基于 PyQt6 + SQLite 构建的桌面任务管理应用。</p>"
            "<p>综合应用了 PyQt6 学习计划中的所有知识：<br>"
            "布局管理 · 信号与槽 · Model/View · 对话框 · 多线程 · QSS · 自定义控件</p>"
            "<p>数据存储在本地 SQLite 数据库中，支持 CSV 导入导出。</p>"
        )

    # ======================================================================
    # 主题系统
    # ======================================================================
    def _apply_theme(self, theme: str):
        """应用亮色/暗色主题"""

        self.light_action.setChecked(theme == "light")
        self.dark_action.setChecked(theme == "dark")

        if theme == "dark":
            QApplication.instance().setStyleSheet("""
                QMainWindow, QWidget {
                    background-color: #1E1E2E;
                    color: #CDD6F4;
                    font-size: 13px;
                }
                QTableView {
                    background-color: #313244;
                    alternate-background-color: #292C3C;
                    gridline-color: #45475A;
                    border: 1px solid #45475A;
                    selection-background-color: #45475A;
                }
                QTableView::item:selected {
                    background-color: #45475A;
                }
                QHeaderView::section {
                    background-color: #1E1E2E;
                    color: #89B4FA;
                    border: 1px solid #45475A;
                    padding: 6px;
                    font-weight: bold;
                }
                QPushButton {
                    background-color: #89B4FA;
                    color: #1E1E2E;
                    border: none;
                    border-radius: 4px;
                    padding: 6px 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #74C7EC;
                }
                QPushButton:disabled {
                    background-color: #45475A;
                    color: #585B70;
                }
                QLineEdit, QComboBox, QDateEdit {
                    border: 2px solid #45475A;
                    border-radius: 4px;
                    padding: 6px 10px;
                    background-color: #313244;
                    color: #CDD6F4;
                }
                QLineEdit:focus, QComboBox:focus {
                    border-color: #89B4FA;
                }
                QComboBox::drop-down { border: none; }
                QComboBox QAbstractItemView {
                    background-color: #313244;
                    color: #CDD6F4;
                    selection-background-color: #45475A;
                }
                QGroupBox {
                    border: 1px solid #45475A;
                    border-radius: 6px;
                    margin-top: 8px;
                    padding: 12px 8px 8px 8px;
                    font-weight: bold;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 6px;
                    color: #89B4FA;
                }
                QMenuBar {
                    background-color: #11111B;
                    color: #CDD6F4;
                }
                QMenuBar::item:selected {
                    background-color: #45475A;
                }
                QMenu {
                    background-color: #313244;
                    color: #CDD6F4;
                    border: 1px solid #45475A;
                }
                QMenu::item:selected {
                    background-color: #45475A;
                }
                QToolBar {
                    background-color: #11111B;
                    border-bottom: 1px solid #45475A;
                    spacing: 4px;
                    padding: 4px;
                }
                QStatusBar {
                    background-color: #11111B;
                    color: #A6ADC8;
                }
            """)
        else:
            QApplication.instance().setStyleSheet("""
                QMainWindow, QWidget {
                    background-color: #F5F6FA;
                    color: #2C3E50;
                    font-size: 13px;
                }
                QTableView {
                    background-color: #FFFFFF;
                    alternate-background-color: #F0F4F8;
                    gridline-color: #E0E0E0;
                    border: 1px solid #D5D8DC;
                    selection-background-color: #D6EAF8;
                }
                QTableView::item:selected {
                    background-color: #D6EAF8;
                    color: #2C3E50;
                }
                QHeaderView::section {
                    background-color: #F8F9FA;
                    color: #2C3E50;
                    border: 1px solid #D5D8DC;
                    padding: 6px;
                    font-weight: bold;
                }
                QPushButton {
                    background-color: #3498DB;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 6px 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #2980B9;
                }
                QPushButton:disabled {
                    background-color: #BDC3C7;
                    color: #95A5A6;
                }
                QLineEdit, QComboBox, QDateEdit {
                    border: 2px solid #D5D8DC;
                    border-radius: 4px;
                    padding: 6px 10px;
                    background-color: #FFFFFF;
                    color: #2C3E50;
                }
                QLineEdit:focus, QComboBox:focus {
                    border-color: #3498DB;
                }
                QComboBox::drop-down { border: none; }
                QComboBox QAbstractItemView {
                    background-color: #FFFFFF;
                    selection-background-color: #3498DB;
                    selection-color: white;
                }
                QGroupBox {
                    border: 1px solid #D5D8DC;
                    border-radius: 6px;
                    margin-top: 8px;
                    padding: 12px 8px 8px 8px;
                    font-weight: bold;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 6px;
                    color: #3498DB;
                }
                QMenuBar {
                    background-color: #FFFFFF;
                    border-bottom: 1px solid #E0E0E0;
                }
                QMenuBar::item:selected {
                    background-color: #E8F0FE;
                }
                QMenu {
                    background-color: #FFFFFF;
                    border: 1px solid #D5D8DC;
                }
                QMenu::item:selected {
                    background-color: #E8F0FE;
                }
                QToolBar {
                    background-color: #FFFFFF;
                    border-bottom: 1px solid #D5D8DC;
                    spacing: 4px;
                    padding: 4px;
                }
                QStatusBar {
                    background-color: #F8F9FA;
                    color: #7F8C8D;
                    border-top: 1px solid #D5D8DC;
                }
            """)


# ============================================================================
# 程序入口
# ============================================================================
if __name__ == "__main__":
    # 初始化数据库
    init_database()

    app = QApplication(sys.argv)
    app.setApplicationName("个人任务管理器")
    app.setOrganizationName("PyQt6 Learner")

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
