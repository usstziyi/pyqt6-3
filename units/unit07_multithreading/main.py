#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit 7: 多线程（QThread）
================================
学习目标:
  1. 理解为什么 GUI 需要多线程
  2. 掌握 QThread 的基本使用
  3. Worker 模式：将耗时逻辑放在工作线程
  4. 线程间安全通信（信号/槽）
  5. QThreadPool + QRunnable（线程池模式）
  6. 理解 GIL 对 PyQt 多线程的影响

参考:
  https://www.riverbankcomputing.com/static/Docs/PyQt6/api/qtcore/qthread.html
  https://doc.qt.io/qt-6/thread-basics.html

核心原则:
  ❌ 绝不要在 主线程（GUI 线程）中执行耗时操作
     → 会阻塞事件循环，界面冻结
  ❌ 绝不要在工作线程中直接操作 GUI 控件
     → Qt 控件不是线程安全的
  ✅ 工作线程通过信号/槽安全地传递数据到主线程
  ✅ 使用 QThread + moveToThread() 或 Worker 模式
"""

import sys
import time
import random
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QProgressBar, QTextEdit, QGroupBox,
    QSpinBox,
)
from PyQt6.QtCore import (
    Qt, QThread, pyqtSignal, QObject, QTimer,
    QThreadPool, QRunnable, pyqtSlot,
)


# ============================================================================
# 方式一：Worker 类 + moveToThread（推荐模式）
# ============================================================================
class Worker(QObject):
    """
    Worker 模式：将耗时逻辑封装在 QObject 子类中。

    步骤:
      1. 创建 QThread 对象
      2. 将 Worker 实例 moveToThread(thread)
      3. 通过信号启动 Worker
      4. Worker 完成后发射 finished 信号
      5. 主线程通过信号/槽接收结果

    优势:
      - Worker 可复用
      - 线程管理代码清晰
      - 避免了 QThread 子类化的复杂性
    """

    # 信号定义
    started = pyqtSignal()                    # 工作开始
    progress = pyqtSignal(int)                # 进度更新（0-100）
    result_ready = pyqtSignal(str)            # 结果就绪
    finished = pyqtSignal()                   # 工作完成
    error_occurred = pyqtSignal(str)          # 错误信息

    def __init__(self, task_name: str, seconds: float):
        super().__init__()
        self._task_name = task_name
        self._seconds = seconds
        self._running = False

    @pyqtSlot()
    def run(self):
        """
        耗时工作逻辑 — 此方法在工作线程中执行。

        ⚠️ 这里不能直接访问 GUI 控件！
        只能通过信号发送数据到主线程。
        """
        self._running = True
        self.started.emit()

        try:
            # 模拟耗时任务（分步执行，报告进度）
            steps = 10
            step_time = self._seconds / steps
            for i in range(steps + 1):
                if not self._running:
                    return  # 支持中途停止

                # 模拟工作
                time.sleep(step_time)

                # 报告进度
                progress_percent = int(i / steps * 100)
                self.progress.emit(progress_percent)

            result = f"✅ 任务 '{self._task_name}' 完成！耗时 {self._seconds:.1f}s"
            self.result_ready.emit(result)

        except Exception as e:
            self.error_occurred.emit(str(e))

        finally:
            self.finished.emit()

    def stop(self):
        """请求停止工作（配合 _running 标志使用）"""
        self._running = False


# ============================================================================
# 方式二：QThread 子类化（传统模式）
# ============================================================================
class DownloadThread(QThread):
    """
    直接继承 QThread，重写 run() 方法。

    ⚠️ 注意事项:
      - 只有 run() 中的代码在新线程中执行
      - 构造函数和其他方法仍在主线程中
      - 不推荐在 Worker 模式出现后使用，但了解它有助于阅读旧代码
    """

    progress = pyqtSignal(int)
    finished_download = pyqtSignal(str)

    def __init__(self, url: str, parent=None):
        super().__init__(parent)
        self._url = url

    def run(self):
        """重写 run() — 在工作线程中执行"""
        # 模拟下载过程
        for i in range(5):
            time.sleep(0.5)  # 模拟网络延迟
            self.progress.emit((i + 1) * 20)

        self.finished_download.emit(f"下载完成: {self._url}")


# ============================================================================
# 方式三：QThreadPool + QRunnable（线程池，适合批量任务）
# ============================================================================
class TaskRunnable(QRunnable):
    """
    QRunnable: 轻量级任务单元，提交到 QThreadPool 执行。

    优势:
      - 自动管理线程池大小（默认 = CPU 核心数）
      - 任务排队执行，资源不会耗尽
      - 适合大量独立小任务
    """

    def __init__(self, task_id: int, callback_signal):
        super().__init__()
        self.task_id = task_id
        # 在 QRunnable 中不能直接定义 pyqtSignal（非 QObject）
        # 需要从外部传入信号
        self.callback = callback_signal
        self.setAutoDelete(True)  # 执行完毕后自动清理

    def run(self):
        """执行任务"""
        # 模拟不同耗时
        time.sleep(random.uniform(0.3, 1.5))
        # 通过传入的信号发送结果
        self.callback.emit(f"任务 #{self.task_id} 完成")


# ============================================================================
# 用于线程池的回调信号对象
# ============================================================================
class ThreadPoolSignals(QObject):
    """独立的 QObject 用于承载 QRunnable 需要发射的信号"""
    task_done = pyqtSignal(str)


# ============================================================================
# 主窗口
# ============================================================================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Unit 7: 多线程")
        self.resize(600, 600)
        self.setMinimumSize(450, 400)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        layout.addWidget(self._build_worker_section())
        layout.addWidget(self._build_thread_section())
        layout.addWidget(self._build_threadpool_section())
        layout.addStretch()

        # 日志输出
        self.log("🚀 多线程演示就绪\n（所有耗时操作在其他线程中执行，GUI 不会冻结）")

        # 线程引用（防止被 GC 回收）
        self._threads = []

    def log(self, text: str):
        """线程安全的日志追加"""
        # findChild 查找日志控件（避免存引用导致循环）
        log_widget = self.findChild(QTextEdit, "log_output")
        if log_widget:
            log_widget.append(text)

    # ------------------------------------------------------------------
    # 区域 1: Worker 模式
    # ------------------------------------------------------------------
    def _build_worker_section(self):
        group = QGroupBox("区域1: Worker + moveToThread（推荐模式）")
        vbox = QVBoxLayout()

        btn_row = QHBoxLayout()
        self.btn_start_worker = QPushButton("启动耗时任务 (3秒)")
        self.btn_start_worker.clicked.connect(self.start_worker)
        btn_row.addWidget(self.btn_start_worker)

        self.btn_stop_worker = QPushButton("停止任务")
        self.btn_stop_worker.clicked.connect(self.stop_worker)
        self.btn_stop_worker.setEnabled(False)
        btn_row.addWidget(self.btn_stop_worker)
        vbox.addLayout(btn_row)

        self.progress_worker = QProgressBar()
        vbox.addWidget(self.progress_worker)

        # 冻结测试按钮（证明 UI 没冻结）
        freeze_test = QPushButton("点击我测试 UI 是否冻结 →")
        freeze_test.clicked.connect(lambda: self.log("✅ UI 响应正常！"))
        vbox.addWidget(freeze_test)

        group.setLayout(vbox)
        return group

    def start_worker(self):
        """启动 Worker 线程"""
        self.btn_start_worker.setEnabled(False)
        self.btn_stop_worker.setEnabled(True)
        self.log("⏳ Worker 任务开始...")

        # 1. 创建 QThread
        thread = QThread()

        # 2. 创建 Worker
        self.worker = Worker("数据处理", 3.0)

        # 3. Worker 移动到线程
        self.worker.moveToThread(thread)

        # 4. 连接信号
        thread.started.connect(self.worker.run)               # 线程启动 → 执行工作
        self.worker.progress.connect(self.progress_worker.setValue)
        self.worker.result_ready.connect(self.log)
        self.worker.error_occurred.connect(lambda e: self.log(f"❌ 错误: {e}"))

        # 5. 清理：工作完成后退出线程并清理
        self.worker.finished.connect(thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        thread.finished.connect(thread.deleteLater)

        # 确保线程退出后清理
        # 注意：finished 信号会先触发 quit()，quit() 后线程触发 finished
        # 所以这里先连接好 deleteLater 信号
        thread.finished.connect(lambda: self._on_worker_done())

        # 6. 保存线程引用（防止被 GC 回收导致 C++ 对象析构崩溃）
        self._threads.append(thread)

        # 7. 启动线程
        thread.start()

    def stop_worker(self):
        """停止 Worker"""
        if hasattr(self, 'worker'):
            self.worker.stop()
            self.log("🛑 已发送停止信号")

    def _on_worker_done(self):
        """Worker 完成后的 UI 更新（在主线程中）"""
        self.btn_start_worker.setEnabled(True)
        self.btn_stop_worker.setEnabled(False)

    # ------------------------------------------------------------------
    # 区域 2: QThread 子类化
    # ------------------------------------------------------------------
    def _build_thread_section(self):
        group = QGroupBox("区域2: QThread 子类化（传统模式）")
        vbox = QVBoxLayout()

        btn = QPushButton("模拟下载文件")
        btn.clicked.connect(self.start_download)
        vbox.addWidget(btn)

        self.progress_download = QProgressBar()
        vbox.addWidget(self.progress_download)

        group.setLayout(vbox)
        return group

    def start_download(self):
        """启动下载线程"""
        self.log("⬇️ 开始下载...")

        self.download_thread = DownloadThread("https://example.com/file.zip")

        # 跨线程信号自动排队（QueuedConnection）
        self.download_thread.progress.connect(self.progress_download.setValue)
        self.download_thread.finished_download.connect(self.log)
        self.download_thread.finished.connect(
            lambda: self.log("📦 下载线程已结束")
        )
        self.download_thread.finished.connect(self.download_thread.deleteLater)

        # 保存引用
        self._threads.append(self.download_thread)
        self.download_thread.start()

    # ------------------------------------------------------------------
    # 区域 3: QThreadPool
    # ------------------------------------------------------------------
    def _build_threadpool_section(self):
        group = QGroupBox("区域3: QThreadPool + QRunnable（线程池）")
        vbox = QVBoxLayout()

        btn_row = QHBoxLayout()
        self.pool_signals = ThreadPoolSignals()
        self.pool_signals.task_done.connect(self.log)

        btn_batch = QPushButton("提交 5 个并发任务")
        btn_batch.clicked.connect(self.submit_tasks)
        btn_row.addWidget(btn_batch)

        spin_count = QSpinBox()
        spin_count.setRange(1, 20)
        spin_count.setValue(5)
        spin_count.setToolTip("任务数量")
        btn_row.addWidget(spin_count)
        self.spin_task_count = spin_count
        vbox.addLayout(btn_row)

        info = QLabel(
            "提示: 默认线程池 = CPU 核心数\n"
            "所有任务排队执行，不会创建过多线程"
        )
        info.setStyleSheet("color: gray;")
        vbox.addWidget(info)

        group.setLayout(vbox)
        return group

    def submit_tasks(self):
        """提交批量任务到线程池"""
        count = self.spin_task_count.value()
        self.log(f"📋 提交 {count} 个任务到线程池...")

        pool = QThreadPool.globalInstance()
        pool.setMaxThreadCount(4)  # 最多 4 个线程同时运行

        for i in range(1, count + 1):
            runnable = TaskRunnable(i, self.pool_signals.task_done)
            pool.start(runnable)  # 提交任务


# ============================================================================
# 程序入口
# ============================================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()

    # 日志输出控件（放在 window 创建后添加，作为子控件）
    log_output = QTextEdit()
    log_output.setObjectName("log_output")
    log_output.setReadOnly(True)
    log_output.setPlaceholderText("运行日志将显示在这里...")
    # 将日志控件添加到中心布局
    central_layout = window.centralWidget().layout()
    central_layout.insertWidget(0, log_output)

    window.show()
    sys.exit(app.exec())

# ============================================================================
# 关键知识点总结：
# ============================================================================
# 1. 永远不在主线程中执行耗时操作 — 否则界面冻结
# 2. 永远不在工作线程中操作 GUI 控件 — 线程不安全
# 3. Worker + moveToThread — 推荐的线程模式
# 4. QThread 子类化 — 传统模式，仅 run() 在新线程
# 5. QThreadPool + QRunnable — 线程池，适合批量任务
# 6. 跨线程信号/槽自动使用 QueuedConnection
# 7. 保存线程引用防止 GC 回收导致崩溃
# 8. finished 信号用于清理（quit → deleteLater）
# 9. Python GIL: CPU 密集型多线程可能不如多进程
# 10. 对于 I/O 密集型任务（网络/文件），GIL 影响有限
