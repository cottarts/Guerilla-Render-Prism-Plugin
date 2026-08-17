# -*- coding: utf-8 -*-

import os
import traceback

from qtpy.QtCore import QTimer
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QApplication, QMainWindow


GUERILLA_ROOT = os.environ.get("GUERILLA_ROOT") or r"C:\Program Files\Guerilla Render"
GUERILLA_ICON = os.path.join(GUERILLA_ROOT, "ui", "guerilla.ico")


GUERILLA_QSS = """
QWidget {
    background-color: #303030;
    color: #d4d4d4;
    selection-background-color: #c57a28;
    selection-color: #101010;
    font-family: Segoe UI, Arial;
    font-size: 9pt;
}

QMainWindow, QDialog {
    background-color: #303030;
}

QMenuBar {
    background-color: #3a3a3a;
    color: #d7d7d7;
    border-bottom: 1px solid #222222;
    spacing: 2px;
}

QMenuBar::item {
    background: transparent;
    padding: 4px 9px;
}

QMenuBar::item:selected {
    background: #4a4a4a;
    color: #f0a145;
}

QMenu {
    background-color: #333333;
    color: #d8d8d8;
    border: 1px solid #4f4f4f;
    padding: 4px;
}

QMenu::item {
    padding: 5px 24px 5px 18px;
}

QMenu::item:selected {
    background-color: #c57a28;
    color: #101010;
}

QTabWidget::pane {
    border: 1px solid #4a4a4a;
    background: #2f2f2f;
}

QTabBar::tab {
    background: #3a3a3a;
    color: #bdbdbd;
    border: 1px solid #4c4c4c;
    border-bottom-color: #353535;
    padding: 5px 11px;
    margin-right: 1px;
}

QTabBar::tab:selected {
    background: #c57a28;
    color: #101010;
    border-color: #d9913d;
}

QTabBar::tab:hover:!selected {
    background: #454545;
    color: #eeeeee;
}

QGroupBox {
    background-color: #303030;
    border: 1px solid #494949;
    border-radius: 2px;
    margin-top: 12px;
    padding-top: 12px;
}

QGroupBox::title {
    color: #d9d9d9;
    subcontrol-origin: margin;
    left: 8px;
    padding: 0 4px;
}

QFrame {
    border-color: #454545;
}

QLabel {
    background: transparent;
    color: #d6d6d6;
}

QPushButton, QToolButton {
    background-color: #3b3b3b;
    color: #dcdcdc;
    border: 1px solid #5a5a5a;
    border-radius: 2px;
    padding: 4px 8px;
}

QPushButton:hover, QToolButton:hover {
    background-color: #474747;
    border-color: #d48a32;
}

QPushButton:pressed, QToolButton:pressed {
    background-color: #252525;
    color: #f0a145;
}

QPushButton:disabled, QToolButton:disabled {
    background-color: #333333;
    color: #777777;
    border-color: #444444;
}

QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #252525;
    color: #e0e0e0;
    border: 1px solid #555555;
    border-radius: 2px;
    padding: 3px 5px;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus,
QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border-color: #d48a32;
}

QComboBox::drop-down {
    border-left: 1px solid #555555;
    width: 18px;
}

QComboBox QAbstractItemView {
    background-color: #282828;
    color: #dddddd;
    selection-background-color: #c57a28;
    selection-color: #101010;
    border: 1px solid #555555;
}

QTreeWidget, QListWidget, QTableWidget, QTableView, QTreeView, QListView {
    background-color: #292929;
    alternate-background-color: #323232;
    color: #d8d8d8;
    border: 1px solid #454545;
    gridline-color: #3e3e3e;
    outline: 0;
}

QTreeWidget::item, QListWidget::item, QTableWidget::item {
    min-height: 20px;
    padding: 2px;
}

QTreeWidget::item:selected, QListWidget::item:selected, QTableWidget::item:selected,
QTreeView::item:selected, QListView::item:selected {
    background-color: #c57a28;
    color: #101010;
}

QTreeWidget::item:hover:!selected, QListWidget::item:hover:!selected,
QTreeView::item:hover:!selected, QListView::item:hover:!selected {
    background-color: #3d3d3d;
}

QHeaderView::section {
    background-color: #3a3a3a;
    color: #d4d4d4;
    border: 0;
    border-right: 1px solid #4b4b4b;
    border-bottom: 1px solid #4b4b4b;
    padding: 4px;
}

QCheckBox, QRadioButton {
    background: transparent;
    color: #d8d8d8;
    spacing: 6px;
}

QCheckBox::indicator, QRadioButton::indicator {
    width: 13px;
    height: 13px;
}

QCheckBox::indicator:unchecked, QRadioButton::indicator:unchecked {
    background-color: #252525;
    border: 1px solid #686868;
}

QCheckBox::indicator:checked, QRadioButton::indicator:checked {
    background-color: #c57a28;
    border: 1px solid #d9913d;
}

QScrollBar:vertical, QScrollBar:horizontal {
    background: #2b2b2b;
    border: 0;
    margin: 0;
}

QScrollBar:vertical {
    width: 12px;
}

QScrollBar:horizontal {
    height: 12px;
}

QScrollBar::handle {
    background: #565656;
    border-radius: 2px;
    min-height: 24px;
    min-width: 24px;
}

QScrollBar::handle:hover {
    background: #6a6a6a;
}

QScrollBar::add-line, QScrollBar::sub-line {
    width: 0;
    height: 0;
}

QSplitter::handle {
    background: #202020;
}

QProgressBar {
    background-color: #252525;
    border: 1px solid #555555;
    color: #dcdcdc;
    text-align: center;
}

QProgressBar::chunk {
    background-color: #c57a28;
}
"""


def _set_guerilla_icon(widget):
    if os.path.exists(GUERILLA_ICON):
        widget.setWindowIcon(QIcon(GUERILLA_ICON))


def _set_guerilla_title(widget):
    projectName = getattr(getattr(widget, "core", None), "projectName", "")
    suffix = " - %s" % projectName if projectName else ""
    objectName = widget.objectName()

    if objectName == "mw_ProjectBrowser":
        widget.setWindowTitle("Guerilla Project Browser%s" % suffix)
    elif objectName == "mw_StateManager":
        widget.setWindowTitle("Guerilla State Manager%s" % suffix)


def apply_guerilla_theme(widget=None):
    app = QApplication.instance()
    if app:
        app.setStyleSheet(GUERILLA_QSS)

    if widget:
        widget.setStyleSheet(GUERILLA_QSS)
        _set_guerilla_icon(widget)
        _set_guerilla_title(widget)

        if isinstance(widget, QMainWindow):
            widget.setDockOptions(
                widget.dockOptions()
                | QMainWindow.AllowNestedDocks
                | QMainWindow.AllowTabbedDocks
            )

        widget.setProperty("guerillaTheme", True)


def _apply_later(widget):
    apply_guerilla_theme(widget)
    QTimer.singleShot(0, lambda: apply_guerilla_theme(widget))
    QTimer.singleShot(250, lambda: apply_guerilla_theme(widget))


def install_callbacks(core, plugin=None):
    for name in (
        "onProjectBrowserStartup",
        "onProjectBrowserShow",
        "onStateManagerOpen",
        "onStateManagerShow",
    ):
        try:
            core.registerCallback(name, _apply_later, plugin=plugin)
        except Exception:
            traceback.print_exc()

    apply_guerilla_theme()
