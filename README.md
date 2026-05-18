# PyQt6 系统学习计划

> 参考官方文档 [PyQt6 v6.11 Reference Guide](https://www.riverbankcomputing.com/static/Docs/PyQt6/) 和社区仓库 [PyQt5/PyQt](https://github.com/PyQt5/PyQt)（PyQt5/6 API 高度兼容）。
>
> 本学习计划将知识拆分为 9 个 Unit + 1 个实战项目，循序渐进。每个 Unit 是一个可直接运行的 `.py` 文件，包含详细注释。

---

## 📋 学习路线图

```
Unit 1: Hello PyQt6        →  第一个窗口，理解 QApplication 事件循环
  │
Unit 2: 布局与基础控件       →  QVBoxLayout/QHBoxLayout/QGridLayout，按钮、标签、输入框
  │
Unit 3: 信号与槽            →  PyQt6 核心通信机制，自定义信号
  │
Unit 4: 对话框与菜单         →  QDialog, QMessageBox, QMenuBar, QToolBar, QStatusBar
  │
Unit 5: Model/View 架构     →  QTableView, QListView, QTreeView, 自定义 Model
  │
Unit 6: 高级控件与自定义      →  QTabWidget, QDockWidget, QGraphicsView, 自定义绘制
  │
Unit 7: 多线程              →  QThread, Worker 模式, 线程安全通信
  │
Unit 8: QSS 样式表          →  控件美化、主题切换、自定义外观
  │
Unit 9: Qt Designer         →  .ui 文件 → pyuic6 转换，视觉化布局
  │
  ▼
实战项目: 个人任务管理器       →  综合所有知识点的完整桌面应用
```

---

## 🔧 环境依赖

### 必需

| 包名 | 版本 | 说明 |
|------|------|------|
| Python | ≥ 3.9 | PyQt6 要求的最低 Python 版本 |
| PyQt6 | ≥ 6.5 | 核心 GUI 框架 |

### 可选（实战项目使用）

| 包名 | 版本 | 说明 |
|------|------|------|
| PyQt6-Charts | ≥ 6.5 | Unit 8 图表展示、实战项目统计图 |
| sqlite3 | 内置 | 实战项目数据持久化（Python 标准库，无需安装） |

### 安装命令

```bash
# 推荐使用虚拟环境
python3 -m venv pyqt6-env
source pyqt6-env/bin/activate   # macOS/Linux
# pyqt6-env\Scripts\activate    # Windows

# 安装核心依赖
pip install PyQt6>=6.5

# 安装可选依赖
pip install PyQt6-Charts>=6.5
```

---

## 📚 参考资料

| 资源 | 链接 |
|------|------|
| PyQt6 官方文档 | https://www.riverbankcomputing.com/static/Docs/PyQt6/ |
| PyQt6 官方主页 | https://www.riverbankcomputing.com/software/pyqt/ |
| PyQt5/PyQt GitHub（示例丰富） | https://github.com/PyQt5/PyQt |
| Qt 6 官方文档（C++ API 参考） | https://doc.qt.io/qt-6/ |
| PyQt6 与 PyQt5 差异 | https://www.riverbankcomputing.com/static/Docs/PyQt6/pyqt5_differences.html |
| Signals & Slots 官方文档 | https://www.riverbankcomputing.com/static/Docs/PyQt6/signals_slots.html |
| pyqt.site 中文社区 | https://pyqt.site |

---

## 🗂️ 目录结构

```
pyqt6-learning/
├── README.md                       ← 本文件
├── unit01_hello_pyqt/main.py       ← 第一个 PyQt6 窗口
├── unit02_layouts_widgets/main.py  ← 布局与基础控件
├── unit03_signals_slots/main.py    ← 信号与槽机制
├── unit04_dialogs_menus/main.py    ← 对话框与菜单栏
├── unit05_model_view/main.py       ← Model/View 架构
├── unit06_advanced_widgets/main.py ← 高级控件与自定义
├── unit07_multithreading/main.py   ← QThread 多线程
├── unit08_qss_styling/main.py      ← QSS 样式表
├── unit09_qt_designer/main.py      ← Qt Designer 工作流
└── project_task_manager/main.py    ← 实战项目：个人任务管理器
```

---

## 🚀 使用方法

```bash
# 每个 Unit 都是独立可运行的
python3 unit01_hello_pyqt/main.py
python3 unit02_layouts_widgets/main.py
# ... 依次运行

# 实战项目
python3 project_task_manager/main.py
```

---

## ⚠️ 注意事项

1. **PyQt6 使用 GPL v3 协议**，商业使用需购买商业许可。
2. PyQt6 移除了 `exec_()` 方法，直接用信号/槽；`qApp` 全局变量也已移除。
3. 枚举使用 Python 标准 `Enum`（而非 PyQt5 的 `IntEnum`）。
4. 本学习计划代码均基于 **PyQt6 v6.5+** 编写，API 保持向后兼容。
5. 所有代码都添加了详尽的中文注释，适合入门学习。
