#!/usr/bin/env python3
import os
import random
import re
import shlex
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import QByteArray, QDir, QEvent, QFileInfo, QMimeData, QPoint, QRect, QSize, Qt, QTimer, QUrl
from PyQt6.QtGui import QAction, QCursor, QDesktopServices, QFileSystemModel, QIcon, QKeySequence, QMovie, QPixmap
from PyQt6.QtPrintSupport import QPrintDialog, QPrinter
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QProgressDialog,
    QStackedWidget,
    QSplitter,
    QStatusBar,
    QTableWidget,
    QTableWidgetItem,
    QToolBar,
    QTreeView,
    QVBoxLayout,
    QWidget,
)

from browser import visible_entries as list_visible_entries
from dialogs import BatchRenameDialog, ConvertDialog, DescriptionDialog, OptionsDialog
from file_ops import copy_or_move_path, delete_path, unique_destination
from image_ops import convert_image, file_size_text, flip_image, image_properties, is_animated_gif, is_image, rotate_image
from modern_icons import ModernFileIconProvider, modern_file_icon, modern_icon
from settings import APP_NAME, AppStore, Settings, apply_shortcut, color_scheme_stylesheet
from viewer import ViewerWindow
from widgets import FileListTable, ImageLabel, ThumbnailList


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.store = AppStore()
        self.current_dir = self.startup_directory(self.store.settings)
        self.clipboard_paths: list[Path] = []
        self.clipboard_cut = False
        self.mode = "browse"
        self.image_files: list[Path] = []
        self.image_index = 0
        self.image_pixmap = QPixmap()
        self.gif_movie: QMovie | None = None
        self.preview_gif_movie: QMovie | None = None
        self.image_zoom = 1.0
        self.view_zoom_before_selection = 1.0
        self.view_source_rect = QRect()
        self.view_selection_start = QPoint()
        self.view_selection_rect = QRect()
        self.view_selecting = False
        self.view_panning = False
        self.view_pan_last_pos = QPoint()
        self.last_browse_selection: str | None = None
        self.thumbnail_icons_loaded = False
        self.slide_timer = QTimer(self)
        self.slide_timer.timeout.connect(self.next_view_image)
        self.browser_toolbar_actions: list[QAction] = []
        self.view_actions: dict[str, QAction] = {}
        self.icon_provider = ModernFileIconProvider()
        self.build_ui()
        self.make_actions()
        self.apply_settings()
        self.change_dir(self.current_dir, remember=False)

    @staticmethod
    def startup_directory(settings: Settings) -> Path:
        if settings.start_most_recent_folder:
            recent = Path(settings.startup_path).expanduser()
            if recent.exists() and recent.is_dir():
                return recent.resolve()
        return Path.home()

    def build_ui(self) -> None:
        self.setWindowTitle(f"{APP_NAME} - {self.current_dir.name}")
        self.resize(1180, 780)
        self.toolbar = QToolBar("Toolbar")
        self.toolbar.setIconSize(QSize(22, 22))
        self.toolbar.setMovable(False)
        self.toolbar.setFloatable(False)
        self.addToolBar(self.toolbar)
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("Folder path")
        self.path_edit.returnPressed.connect(lambda: self.change_dir(Path(self.path_edit.text()).expanduser()))
        self.tree = QTreeView()
        self.tree.setAlternatingRowColors(False)
        self.dir_model = QFileSystemModel(self)
        self.dir_model.setIconProvider(self.icon_provider)
        self.dir_model.setFilter(QDir.Filter.AllDirs | QDir.Filter.NoDotAndDotDot | QDir.Filter.Drives)
        self.dir_model.setRootPath(QDir.rootPath())
        self.tree.setModel(self.dir_model)
        self.tree.setHeaderHidden(True)
        for column in range(1, self.dir_model.columnCount()):
            self.tree.hideColumn(column)
        self.tree.clicked.connect(self.on_tree_clicked)
        self.favorites_list = QListWidget()
        self.favorites_list.setToolTip("Favorite folders")
        self.favorites_list.setAlternatingRowColors(True)
        self.favorites_list.itemDoubleClicked.connect(self.on_favorite_item_activated)
        self.favorites_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.favorites_list.customContextMenuRequested.connect(self.show_favorites_context_menu)
        self.preview = QLabel("Preview")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setMinimumHeight(190)
        self.preview.setStyleSheet("background: #efefef; border: 1px solid #9a9a9a;")
        self.left_splitter = QSplitter(Qt.Orientation.Vertical)
        self.left_splitter.setHandleWidth(2)
        self.left_splitter.addWidget(self.tree)
        self.left_splitter.addWidget(self.favorites_list)
        self.left_splitter.addWidget(self.preview)
        self.left_splitter.setSizes([390, 100, 170])
        self.table = FileListTable(0, 4)
        self.table.setHorizontalHeaderLabels(["Name+", "Size", "Image Properties", "Description"])
        header = self.table.horizontalHeader()
        header.setSectionsClickable(True)
        header.setSortIndicatorShown(True)
        header.sectionClicked.connect(self.sort_by_header_column)
        for col, width in enumerate([280, 90, 170, 220]):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.Interactive)
            self.table.setColumnWidth(col, width)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.update_preview)
        self.table.itemDoubleClicked.connect(self.open_selected)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_browser_context_menu)
        self.thumbnail_list = ThumbnailList()
        self.thumbnail_list.itemSelectionChanged.connect(self.update_preview)
        self.thumbnail_list.itemDoubleClicked.connect(self.open_selected)
        self.thumbnail_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.thumbnail_list.customContextMenuRequested.connect(self.show_browser_context_menu)
        self.file_view_stack = QStackedWidget()
        self.file_view_stack.addWidget(self.table)
        self.file_view_stack.addWidget(self.thumbnail_list)
        main = QSplitter(Qt.Orientation.Horizontal)
        main.setHandleWidth(2)
        main.addWidget(self.left_splitter)
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(8, 8, 8, 8)
        right_layout.setSpacing(8)
        right_layout.addWidget(self.path_edit)
        right_layout.addWidget(self.file_view_stack)
        main.addWidget(right)
        main.setSizes([365, 695])
        self.browser_widget = main
        self.view_label = ImageLabel()
        self.view_label.setMouseTracking(True)
        self.view_label.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.view_label.customContextMenuRequested.connect(self.show_view_mode_context_menu)
        self.view_label.installEventFilter(self)
        self.central_stack = QStackedWidget()
        self.central_stack.addWidget(self.browser_widget)
        self.central_stack.addWidget(self.view_label)
        self.setCentralWidget(self.central_stack)
        self.status.showMessage("Ready")

    def make_actions(self) -> None:
        file_menu = self.menuBar().addMenu("&File")
        self.new_folder_action = self.add_action(file_menu, "&New Folder", None, self.new_folder, "folder-new")
        self.open_action = self.add_action(file_menu, "&Open", QKeySequence.StandardKey.Open, self.open_selected, "document-open")
        self.preview_action = self.add_action(file_menu, "&Preview", "Ctrl+Shift+V", self.update_preview, "view-preview")
        self.add_favorite_action = self.add_action(file_menu, "Add to &favorites...", None, self.add_favorite, "emblem-favorite")
        file_menu.addSeparator()
        self.print_action = self.add_action(file_menu, "&Print...", QKeySequence.StandardKey.Print, self.print_selected, "document-print")
        self.print_setup_action = self.add_action(file_menu, "Print set&up...", None, self.print_selected, "document-page-setup")
        file_menu.addSeparator()
        self.exit_action = self.add_action(file_menu, "E&xit", "Alt+X", self.close, "application-exit")
        edit_menu = self.menuBar().addMenu("&Edit")
        self.cut_action = self.add_action(edit_menu, "Cu&t", QKeySequence.StandardKey.Cut, self.cut_files, "edit-cut")
        self.copy_action = self.add_action(edit_menu, "&Copy", QKeySequence.StandardKey.Copy, self.copy_files, "edit-copy")
        self.paste_action = self.add_action(edit_menu, "&Paste", QKeySequence.StandardKey.Paste, self.paste_files, "edit-paste")
        self.delete_action = self.add_action(edit_menu, "&Delete", QKeySequence.StandardKey.Delete, self.delete_files, "edit-delete")
        edit_menu.addSeparator()
        self.select_all_action = self.add_action(edit_menu, "Select &All Files", QKeySequence.StandardKey.SelectAll, self.table.selectAll, "edit-select-all")
        edit_menu.addSeparator()
        self.copy_to_action = self.add_action(edit_menu, "Copy &to...", "Ctrl+Shift+C", lambda: self.copy_or_move_to(False), "go-jump")
        self.move_to_action = self.add_action(edit_menu, "&Move to...", "Alt+M", lambda: self.copy_or_move_to(True), "go-next")
        self.rename_action = self.add_action(edit_menu, "&Rename", Qt.Key.Key_F2, self.rename_file, "edit-rename")
        self.describe_action = self.add_action(edit_menu, "&Describe...", "Ctrl+D", self.describe_file, "document-properties")
        self.remove_favorite_action = self.add_action(edit_menu, "Remove From Fa&vorites", None, self.remove_selected_favorite, "list-remove")
        view_menu = self.menuBar().addMenu("&View")
        self.controls_menu = view_menu.addMenu("&Controls")
        self.control_actions: dict[str, QAction] = {}
        self.add_control_action("show_toolbar", "&Toolbar", "Ctrl+Shift+T")
        self.add_control_action("show_statusbar", "&Status Bar", "Ctrl+Shift+B")
        self.add_control_action("show_path_box", "&Path Box", "Ctrl+Shift+D")
        self.add_control_action("show_folder_tree", "&Folder Tree", "Ctrl+Shift+F")
        self.add_control_action("show_favorites", "&Favorites", "Ctrl+Shift+Q")
        self.add_control_action("show_preview", "&Preview Area", "Ctrl+Shift+P")
        view_menu.addSeparator()
        self.view_mode_action = self.add_action(view_menu, "&View Mode", Qt.Key.Key_Return, self.open_view_mode, "image-x-generic")
        self.browse_action = self.add_action(view_menu, "&Browse", Qt.Key.Key_F8, self.focus_browser, "folder")
        self.favorites_menu = view_menu.addMenu("&Favorite List")
        self.populate_favorites_menu()
        self.thumbnail_action = self.add_action(view_menu, "&Thumbnails", Qt.Key.Key_F9, self.thumbnail_view, "view-grid")
        self.big_icons_action = self.add_action(view_menu, "&Big Icons", None, self.large_icon_view, "view-list-icons")
        self.small_icons_action = self.add_action(view_menu, "&Small Icons", Qt.Key.Key_F10, self.small_icon_view, "view-list-icons")
        self.list_action = self.add_action(view_menu, "&List", None, self.compact_view, "view-list-text")
        self.details_action = self.add_action(view_menu, "&Details", Qt.Key.Key_F11, self.details_view, "view-list-details")
        view_menu.addSeparator()
        self.show_columns_menu = view_menu.addMenu("Show &Columns")
        for col in range(self.table.columnCount()):
            action = QAction(self.table.horizontalHeaderItem(col).text(), self)
            action.setCheckable(True)
            action.setChecked(not self.table.isColumnHidden(col))
            action.toggled.connect(lambda checked, c=col: self.table.setColumnHidden(c, not checked))
            self.show_columns_menu.addAction(action)
        self.hidden_action = QAction("Show &Hidden Files", self)
        self.hidden_action.setCheckable(True)
        self.hidden_action.triggered.connect(self.toggle_hidden)
        view_menu.addAction(self.hidden_action)
        self.refresh_action = self.add_action(view_menu, "&Refresh", Qt.Key.Key_F5, self.refresh, "view-refresh")
        tools_menu = self.menuBar().addMenu("&Tools")
        self.shell_action = self.add_action(tools_menu, "&Shell", None, self.open_selected_external, "system-run")
        self.open_with_action = self.add_action(tools_menu, "Open &With...", None, self.open_with, "application-x-executable")
        self.convert_action = self.add_action(tools_menu, "&Convert...", "Ctrl+F", self.convert_files, "document-save-as")
        self.rename_series_action = self.add_action(tools_menu, "Generate file &listing", "Ctrl+G", self.generate_listing, "text-x-generic")
        self.batch_rename_action = self.add_action(tools_menu, "&Rename...", "Alt+R", self.batch_rename, "edit-rename")
        self.jpeg_rotate_action = self.add_action(tools_menu, "&JPEG Rotate", "Ctrl+R", self.jpeg_rotate, "object-rotate-right")
        tools_menu.addSeparator()
        self.options_action = self.add_action(tools_menu, "&Options...", "Ctrl+O", self.options, "preferences-system")
        help_menu = self.menuBar().addMenu("&Help")
        self.contents_action = self.add_action(help_menu, "&Contents", Qt.Key.Key_F1, self.help_contents, "help-contents")
        self.keyboard_action = self.add_action(help_menu, "&Keyboard", None, self.help_shortcuts, "input-keyboard")
        self.web_action = self.add_action(help_menu, "&Web page", None, lambda: QDesktopServices.openUrl(QUrl("https://www.acdsee.com/")), "applications-internet")
        help_menu.addSeparator()
        self.about_action = self.add_action(help_menu, "&About ACDSee...", None, self.about, "help-about")
        self.browser_toolbar_actions = [
            self.open_action,
            self.preview_action,
            self.cut_action,
            self.copy_action,
            self.paste_action,
            self.delete_action,
            self.print_action,
            self.refresh_action,
            self.options_action,
            self.about_action,
        ]
        for action in self.browser_toolbar_actions:
            self.toolbar.addAction(action)
        self.browser_mode_actions = [
            self.new_folder_action,
            self.open_action,
            self.preview_action,
            self.add_favorite_action,
            self.cut_action,
            self.copy_action,
            self.paste_action,
            self.delete_action,
            self.select_all_action,
            self.copy_to_action,
            self.move_to_action,
            self.rename_action,
            self.describe_action,
            self.remove_favorite_action,
            self.view_mode_action,
            self.browse_action,
            self.thumbnail_action,
            self.big_icons_action,
            self.small_icons_action,
            self.list_action,
            self.details_action,
            self.refresh_action,
            self.shell_action,
            self.open_with_action,
            self.convert_action,
            self.rename_series_action,
            self.batch_rename_action,
            self.jpeg_rotate_action,
        ]
        self.make_view_mode_actions()
        self.set_view_actions_enabled(False)

    def add_action(self, menu, text, shortcut, slot, icon_name: str | None = None) -> QAction:
        action = QAction(modern_icon(icon_name), text, self)
        apply_shortcut(action, shortcut)
        action.triggered.connect(slot)
        menu.addAction(action)
        return action

    def make_view_mode_actions(self) -> None:
        specs = [
            ("browse", "&Browse Mode", Qt.Key.Key_Escape, self.exit_view_mode, "view-list-details"),
            ("previous", "&Previous", Qt.Key.Key_PageUp, self.previous_view_image, "go-previous"),
            ("next", "&Next", Qt.Key.Key_PageDown, self.next_view_image, "go-next"),
            ("zoom_in", "Zoom &in", ["+", "="], lambda: self.set_view_zoom(self.image_zoom * 1.25), "zoom-in"),
            ("zoom_out", "Zoom &out", "-", lambda: self.set_view_zoom(self.image_zoom / 1.25), "zoom-out"),
            ("actual_size", "&No Zoom", "0", lambda: self.set_view_zoom(1.0), "zoom-original"),
            ("fit_image", "&Fit image", "Ctrl+0", self.fit_view_image, "zoom-fit-best"),
            ("fullscreen", "&Full screen", Qt.Key.Key_F11, self.toggle_fullscreen, "view-fullscreen"),
            ("slideshow", "&Slide show", Qt.Key.Key_F5, self.toggle_main_slideshow, "media-playback-start"),
            ("rotate_left", "Rotate &left", "Ctrl+L", lambda: self.rotate_view_image(-90), "object-rotate-left"),
            ("rotate_right", "Rotate &right", "Ctrl+R", lambda: self.rotate_view_image(90), "object-rotate-right"),
            ("flip_horizontal", "&Flip horizontal", "Ctrl+H", lambda: self.flip_view_image("horizontal"), "object-flip-horizontal"),
            ("flip_vertical", "Flip &vertical", "Ctrl+J", lambda: self.flip_view_image("vertical"), "object-flip-vertical"),
            ("copy_path", "Copy &path", None, self.copy_view_path, "edit-copy"),
            ("print", "&Print...", QKeySequence.StandardKey.Print, self.print_view_image, "document-print"),
            ("open_folder", "Open containing &folder", None, self.open_view_containing_folder, "folder-open"),
            ("options", "&Options...", "Ctrl+O", self.options, "preferences-system"),
        ]
        for name, text, shortcut, slot, icon_name in specs:
            action = QAction(modern_icon(icon_name), text, self)
            apply_shortcut(action, shortcut)
            action.triggered.connect(lambda checked=False, callback=slot: self.run_view_action(callback))
            self.addAction(action)
            self.view_actions[name] = action

    def run_view_action(self, callback) -> None:
        self.reset_temporary_view_zoom(render=True)
        callback()

    def set_view_actions_enabled(self, enabled: bool) -> None:
        for action in self.view_actions.values():
            action.setEnabled(enabled)

    def add_control_action(self, setting_name: str, text: str, shortcut: str) -> QAction:
        action = QAction(text, self)
        action.setCheckable(True)
        action.setShortcut(shortcut)
        action.toggled.connect(lambda checked, name=setting_name: self.set_control_visible(name, checked))
        self.controls_menu.addAction(action)
        self.control_actions[setting_name] = action
        return action

    def apply_settings(self) -> None:
        self.apply_color_scheme()
        self.toolbar.setVisible(self.store.settings.show_toolbar)
        self.status.setVisible(self.store.settings.show_statusbar)
        self.menuBar().setVisible(self.store.settings.show_menu)
        self.path_edit.setVisible(self.store.settings.show_path_box)
        self.tree.setVisible(self.store.settings.show_folder_tree)
        self.favorites_list.setVisible(self.store.settings.show_favorites)
        self.preview.setVisible(self.store.settings.show_preview)
        self.left_splitter.setVisible(
            self.store.settings.show_folder_tree or self.store.settings.show_favorites or self.store.settings.show_preview
        )
        self.table.setShowGrid(self.store.settings.show_gridlines)
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
            if self.store.settings.full_row_select
            else QTableWidget.SelectionBehavior.SelectItems
        )
        if self.store.settings.column_auto_width:
            self.table.resizeColumnsToContents()
        self.table.horizontalHeader().setStretchLastSection(False)
        for col in range(self.table.columnCount()):
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeMode.Interactive)
        self.update_sort_indicator()
        self.hidden_action.setChecked(self.store.settings.show_hidden)
        for setting_name, action in getattr(self, "control_actions", {}).items():
            action.blockSignals(True)
            action.setChecked(bool(getattr(self.store.settings, setting_name)))
            action.blockSignals(False)
        self.apply_browse_mode()

    def apply_color_scheme(self) -> None:
        scheme = self.store.settings.color_scheme
        app = QApplication.instance()
        if app:
            app.setStyleSheet(color_scheme_stylesheet(scheme))
        preview_styles = {
            "Modern Studio": (
                "background: #ffffff; color: #4f5a5e; border: 1px solid #c5d0d3; "
                "border-radius: 6px; padding: 8px;"
            ),
            "Modern Graphite": (
                "background: #17191d; color: #c9c3b8; border: 1px solid #4a5058; "
                "border-radius: 6px; padding: 8px;"
            ),
            "Classic": "background: #efefef; color: #202020; border: 1px solid #9a9a9a;",
            "Windows 95": (
                "background: #ffffff; color: #000000; "
                "border-top: 1px solid #808080; border-left: 1px solid #808080; "
                "border-right: 1px solid #ffffff; border-bottom: 1px solid #ffffff;"
            ),
            "Windows Modern": (
                "background: #fbfbfb; color: #101010; "
                "border-top: 1px solid #7f8585; border-left: 1px solid #7f8585; "
                "border-right: 1px solid #f5f6f6; border-bottom: 1px solid #f5f6f6;"
            ),
            "Light": "background: #ffffff; color: #202020; border: 1px solid #b9b6aa;",
            "Dark": "background: #151619; color: #f0f0f0; border: 1px solid #4a4d55;",
            "Slate": "background: #11181d; color: #f2efe6; border: 1px solid #596773;",
            "High Contrast": "background: #000000; color: #ffffff; border: 1px solid #ffffff;",
        }
        view_styles = {
            "Modern Studio": "background: #18191b; color: #f5f2eb;",
            "Modern Graphite": "background: #0f1114; color: #f0eee8;",
            "Classic": "background: #202020; color: #e8e8e8;",
            "Windows 95": "background: #000000; color: #ffffff;",
            "Windows Modern": "background: #101213; color: #f6f6f6;",
            "Light": "background: #f2f2ee; color: #202020;",
            "Dark": "background: #0f1012; color: #f0f0f0;",
            "Slate": "background: #0e1519; color: #f2efe6;",
            "High Contrast": "background: #000000; color: #ffffff;",
        }
        self.preview.setStyleSheet(preview_styles.get(scheme, preview_styles["Classic"]))
        self.view_label.setStyleSheet(view_styles.get(scheme, view_styles["Classic"]))
        thumb_styles = {
            "Modern Studio": (
                "QListWidget { background: #ffffff; color: #202326; border: 1px solid #c5d0d3; "
                "border-radius: 6px; selection-background-color: #176b5b; selection-color: #ffffff; } "
                "QListWidget::item { padding: 6px; border-radius: 5px; } "
                "QListWidget::item:hover { background: #edf5f4; }"
            ),
            "Modern Graphite": (
                "QListWidget { background: #17191d; color: #f0eee8; border: 1px solid #4a5058; "
                "border-radius: 6px; selection-background-color: #d08c45; selection-color: #111316; } "
                "QListWidget::item { padding: 6px; border-radius: 5px; } "
                "QListWidget::item:hover { background: #2f3838; }"
            ),
            "Classic": "QListWidget { background: #ffffff; color: #202020; border: 1px solid #9a9a9a; }",
            "Windows 95": "QListWidget { background: #ffffff; color: #000000; selection-background-color: #000080; selection-color: #ffffff; }",
            "Windows Modern": "QListWidget { background: #fbfbfb; color: #101010; selection-background-color: #071a78; selection-color: #ffffff; }",
            "Light": "QListWidget { background: #ffffff; color: #202020; border: 1px solid #b9b6aa; }",
            "Dark": "QListWidget { background: #151619; color: #f0f0f0; border: 1px solid #4a4d55; }",
            "Slate": "QListWidget { background: #11181d; color: #f2efe6; border: 1px solid #596773; }",
            "High Contrast": "QListWidget { background: #000000; color: #ffffff; border: 1px solid #ffffff; }",
        }
        self.thumbnail_list.setStyleSheet(thumb_styles.get(scheme, thumb_styles["Classic"]))

    def apply_browse_mode(self) -> None:
        mode = self.store.settings.view_mode
        selection_before = self.current_browse_selection_path()
        if mode in {"thumbnails", "large_icons", "small_icons"}:
            self.file_view_stack.setCurrentWidget(self.thumbnail_list)
            base_width = self.store.settings.thumbnail_width
            base_height = self.store.settings.thumbnail_height
            border = self.store.settings.thumbnail_border
            if mode == "large_icons":
                self.thumbnail_list.apply_icon_layout(max(base_width, 160), max(base_height, 120), border + 2)
            elif mode == "small_icons":
                self.thumbnail_list.apply_icon_layout(max(48, base_width // 2), max(36, base_height // 2), max(2, border // 2), compact=True)
            else:
                self.thumbnail_list.apply_icon_layout(base_width, base_height, border)
            self.load_thumbnail_icons()
        else:
            self.file_view_stack.setCurrentWidget(self.table)
            if mode == "list":
                self.table.setColumnHidden(1, True)
                self.table.setColumnHidden(2, True)
                self.table.setColumnHidden(3, True)
            else:
                for col in range(self.table.columnCount()):
                    self.table.setColumnHidden(col, False)
        self.restore_browse_selection(selection_before)
        self.update_preview()

    def set_control_visible(self, setting_name: str, checked: bool) -> None:
        setattr(self.store.settings, setting_name, checked)
        self.store.save_settings()
        self.apply_settings()

    def on_tree_clicked(self, index) -> None:
        path = Path(self.dir_model.filePath(index))
        if path.is_dir():
            self.change_dir(path)

    def change_dir(self, path: Path, remember: bool = True) -> None:
        path = path.expanduser().resolve()
        if not path.exists() or not path.is_dir():
            QMessageBox.warning(self, "Open", f"Folder does not exist:\n{path}")
            return
        self.current_dir = path
        self.path_edit.setText(str(path))
        self.setWindowTitle(f"{APP_NAME} - {path.name}")
        self.tree.setCurrentIndex(self.dir_model.index(str(path)))
        self.refresh()
        if remember:
            self.store.settings.startup_path = str(path)
            self.store.save_settings()

    def visible_entries(self) -> list[Path]:
        entries = list_visible_entries(
            self.current_dir,
            show_hidden=self.store.settings.show_hidden,
            hide_non_images=self.store.settings.hide_non_images,
        )
        return self.sorted_entries(entries)

    def sorted_entries(self, entries: list[Path]) -> list[Path]:
        column = max(0, min(self.store.settings.sort_column, 3))
        ascending = self.store.settings.sort_ascending

        def key(path: Path):
            if column == 1:
                value = path.stat().st_size if path.is_file() else -1
            elif column == 2:
                value = image_properties(path).lower()
            elif column == 3:
                value = self.store.descriptions.get(str(path), "").lower()
            else:
                value = path.name.lower()
            return (value, path.name.lower())

        dirs = sorted([path for path in entries if path.is_dir()], key=key, reverse=not ascending)
        files = sorted([path for path in entries if not path.is_dir()], key=key, reverse=not ascending)
        return dirs + files

    def sort_by_header_column(self, column: int) -> None:
        if self.store.settings.sort_column == column:
            self.store.settings.sort_ascending = not self.store.settings.sort_ascending
        else:
            self.store.settings.sort_column = column
            self.store.settings.sort_ascending = True
        self.store.save_settings()
        self.update_sort_indicator()
        self.refresh()

    def update_sort_indicator(self) -> None:
        sort_order = Qt.SortOrder.AscendingOrder if self.store.settings.sort_ascending else Qt.SortOrder.DescendingOrder
        sort_column = max(0, min(self.store.settings.sort_column, self.table.columnCount() - 1))
        self.table.horizontalHeader().setSortIndicator(sort_column, sort_order)

    def active_browse_widget(self):
        return self.thumbnail_list if self.file_view_stack.currentWidget() is self.thumbnail_list else self.table

    def current_browse_selection_path(self) -> str | None:
        path = self.selected_path(include_parent=True)
        return str(path) if path else None

    def restore_browse_selection(self, preferred: str | None = None) -> None:
        target = preferred or self.last_browse_selection
        if not target:
            if self.active_browse_widget() is self.table and self.table.rowCount():
                self.table.selectRow(0)
            elif self.active_browse_widget() is self.thumbnail_list and self.thumbnail_list.count():
                self.thumbnail_list.setCurrentRow(0)
            return
        if self.active_browse_widget() is self.table:
            for row in range(self.table.rowCount()):
                item = self.table.item(row, 0)
                if item and item.data(Qt.ItemDataRole.UserRole) == target:
                    self.table.selectRow(row)
                    self.table.scrollToItem(item)
                    return
        else:
            for row in range(self.thumbnail_list.count()):
                item = self.thumbnail_list.item(row)
                if item and item.data(Qt.ItemDataRole.UserRole) == target:
                    self.thumbnail_list.setCurrentRow(row)
                    self.thumbnail_list.scrollToItem(item)
                    return

    def refresh(self) -> None:
        entries = self.visible_entries()
        selection_before = self.current_browse_selection_path()
        self.thumbnail_icons_loaded = False
        self.table.setUpdatesEnabled(False)
        self.thumbnail_list.setUpdatesEnabled(False)
        self.table.blockSignals(True)
        self.thumbnail_list.blockSignals(True)
        try:
            self.table.setRowCount(0)
            self.thumbnail_list.clear()
            if self.current_dir.parent != self.current_dir:
                self.add_row(self.current_dir.parent)
            for path in entries:
                self.add_row(path)
        finally:
            self.table.blockSignals(False)
            self.thumbnail_list.blockSignals(False)
            self.table.setUpdatesEnabled(True)
            self.thumbnail_list.setUpdatesEnabled(True)
        image_count = sum(1 for p in entries if is_image(p))
        total_size = sum(p.stat().st_size for p in entries if p.is_file())
        self.status.showMessage(f"Total {len(entries)} items ({image_count} images, {total_size / (1024 * 1024):.1f} MB)")
        self.last_browse_selection = selection_before
        self.apply_browse_mode()
        self.restore_browse_selection(selection_before)
        self.update_preview()

    def add_row(self, path: Path) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)
        name = ".." if path == self.current_dir.parent else path.name
        name_item = QTableWidgetItem(name)
        name_item.setData(Qt.ItemDataRole.UserRole, str(path))
        if name == "..":
            name_item.setToolTip("Open parent folder")
        info = QFileInfo(str(path))
        name_item.setIcon(modern_file_icon(info))
        self.table.setItem(row, 0, name_item)
        size_text = ""
        if path.is_file():
            size_text = (
                f"{max(1, (path.stat().st_size + 1023) // 1024)} KB"
                if self.store.settings.show_file_sizes_kb
                else file_size_text(path)
            )
        self.table.setItem(row, 1, QTableWidgetItem(size_text))
        self.table.setItem(row, 2, QTableWidgetItem(image_properties(path)))
        self.table.setItem(row, 3, QTableWidgetItem(self.store.descriptions.get(str(path), "")))
        thumb_item = QListWidgetItem(modern_file_icon(info), name)
        thumb_item.setData(Qt.ItemDataRole.UserRole, str(path))
        thumb_item.setToolTip(str(path))
        self.thumbnail_list.addItem(thumb_item)

    def load_thumbnail_icons(self) -> None:
        if self.thumbnail_icons_loaded:
            return
        self.thumbnail_icons_loaded = True
        self.thumbnail_list.setUpdatesEnabled(False)
        try:
            for index in range(self.thumbnail_list.count()):
                item = self.thumbnail_list.item(index)
                if not item:
                    continue
                path = Path(item.data(Qt.ItemDataRole.UserRole))
                if not path.is_file() or not is_image(path):
                    continue
                pixmap = QPixmap(str(path))
                if not pixmap.isNull():
                    item.setIcon(QIcon(pixmap))
        finally:
            self.thumbnail_list.setUpdatesEnabled(True)

    def is_parent_row(self, row: int) -> bool:
        item = self.table.item(row, 0)
        return bool(item and item.text() == ".." and Path(item.data(Qt.ItemDataRole.UserRole)) == self.current_dir.parent)

    def selected_paths(self, include_parent: bool = False) -> list[Path]:
        paths: list[Path] = []
        if self.active_browse_widget() is self.table:
            rows = sorted({idx.row() for idx in self.table.selectedIndexes()})
            for row in rows:
                item = self.table.item(row, 0)
                if item:
                    if not include_parent and self.is_parent_row(row):
                        continue
                    paths.append(Path(item.data(Qt.ItemDataRole.UserRole)))
        else:
            for index in range(self.thumbnail_list.count()):
                item = self.thumbnail_list.item(index)
                if not item.isSelected():
                    continue
                path = Path(item.data(Qt.ItemDataRole.UserRole))
                if not include_parent and path == self.current_dir.parent and item.text() == "..":
                    continue
                paths.append(path)
        return paths

    def selected_image_paths(self) -> list[Path]:
        return [path for path in self.selected_paths() if path.is_file() and is_image(path)]

    def selected_path(self, include_parent: bool = False) -> Path | None:
        paths = self.selected_paths(include_parent=include_parent)
        return paths[0] if paths else None

    def update_preview(self) -> None:
        path = self.selected_path()
        if path and path.is_file() and is_image(path):
            if self.should_animate_preview_gif(path):
                self.start_preview_gif_movie(path)
                self.status.showMessage(f"{path.name}  {file_size_text(path)}  {image_properties(path)}")
                return
            self.stop_preview_gif_movie()
            pixmap = QPixmap(str(path))
            scaled = pixmap.scaled(self.preview.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.preview.setPixmap(scaled)
            self.status.showMessage(f"{path.name}  {file_size_text(path)}  {image_properties(path)}")
        else:
            self.stop_preview_gif_movie()
            self.preview.setPixmap(QPixmap())
            self.preview.setText("Preview")

    def should_animate_preview_gif(self, path: Path) -> bool:
        return not self.store.settings.display_disable_gif_animation and is_animated_gif(path)

    def start_preview_gif_movie(self, path: Path) -> None:
        if self.preview_gif_movie is None or Path(self.preview_gif_movie.fileName()) != path:
            self.stop_preview_gif_movie()
            self.preview_gif_movie = QMovie(str(path))
            self.preview.setMovie(self.preview_gif_movie)
        preview_size = self.preview.size()
        scaled_size = QSize(max(1, preview_size.width()), max(1, preview_size.height()))
        self.preview_gif_movie.setScaledSize(scaled_size)
        self.preview.setText("")
        if self.preview_gif_movie.state() != QMovie.MovieState.Running:
            self.preview_gif_movie.start()

    def stop_preview_gif_movie(self) -> None:
        if self.preview_gif_movie is not None:
            self.preview_gif_movie.stop()
            self.preview_gif_movie = None
        self.preview.setMovie(None)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.mode == "view" and self.store.settings.viewer_fit_window:
            self.fit_view_image()
        else:
            self.update_preview()

    def open_selected(self) -> None:
        path = self.selected_path(include_parent=True)
        selected_view_images = self.selected_image_paths() if len(self.selected_paths()) > 1 else None
        if not path:
            name, _ = QFileDialog.getOpenFileName(self, "Open", str(self.current_dir))
            path = Path(name) if name else None
        if not path:
            return
        if path.is_dir():
            self.change_dir(path)
        elif is_image(path):
            self.enter_view_mode(path, selected_view_images)
        else:
            self.open_external(path)

    def open_view_mode(self) -> None:
        path = self.selected_path()
        if not path or not path.is_file() or not is_image(path):
            QMessageBox.information(self, "View Mode", "Select an image file to enter View Mode.")
            return
        selected_view_images = self.selected_image_paths() if len(self.selected_paths()) > 1 else None
        self.enter_view_mode(path, selected_view_images)

    def enter_view_mode(self, path: Path, selected_images: list[Path] | None = None) -> None:
        self.mode = "view"
        self.restore_view_window_geometry()
        self.image_files = selected_images or [p for p in self.visible_entries() if p.is_file() and is_image(p)]
        if path not in self.image_files:
            self.image_files = [path]
        self.image_index = self.image_files.index(path)
        self.central_stack.setCurrentWidget(self.view_label)
        self.toolbar.clear()
        for name in [
            "browse",
            "previous",
            "next",
            "zoom_in",
            "zoom_out",
            "fit_image",
            "actual_size",
            "rotate_left",
            "rotate_right",
            "slideshow",
            "print",
            "open_folder",
        ]:
            self.toolbar.addAction(self.view_actions[name])
        self.set_view_actions_enabled(True)
        for action in self.browser_mode_actions:
            action.setEnabled(False)
        self.load_view_image()
        self.view_label.setFocus()
        if self.store.settings.viewer_fullscreen:
            self.showFullScreen()
        if self.store.settings.viewer_snap_cursor_to_buttons:
            self.snap_cursor_to_view_mode_button()

    def exit_view_mode(self) -> None:
        if self.mode != "view":
            return
        self.save_view_window_geometry()
        self.slide_timer.stop()
        self.view_panning = False
        self.view_label.setCursor(Qt.CursorShape.ArrowCursor)
        if self.isFullScreen():
            self.showNormal()
        self.mode = "browse"
        self.central_stack.setCurrentWidget(self.browser_widget)
        self.toolbar.clear()
        for action in self.browser_toolbar_actions:
            self.toolbar.addAction(action)
        self.set_view_actions_enabled(False)
        for action in self.browser_mode_actions:
            action.setEnabled(True)
        self.apply_settings()
        self.refresh()
        if self.store.settings.viewer_snap_cursor_to_buttons:
            self.snap_cursor_to_browse_mode_button()

    def current_view_path(self) -> Path | None:
        if not self.image_files:
            return None
        return self.image_files[self.image_index]

    def load_view_image(self) -> None:
        path = self.current_view_path()
        if not path:
            self.view_label.setText("No image")
            return
        self.stop_view_gif_movie()
        self.image_pixmap = QPixmap(str(path))
        self.view_label.reset_pan()
        self.clear_view_selection()
        self.view_source_rect = QRect()
        self.view_zoom_before_selection = self.image_zoom
        self.apply_view_auto_window_size()
        if self.store.settings.viewer_fit_window:
            self.fit_view_image()
        else:
            self.set_view_zoom(self.image_zoom)
        title = str(path) if self.store.settings.viewer_show_full_path else path.name
        self.setWindowTitle(f"{title} - {APP_NAME}")
        self.status.showMessage(f"{path.name}  {file_size_text(path)}  {image_properties(path)}")

    def restore_view_window_geometry(self) -> None:
        if not self.store.settings.viewer_save_window_pos:
            return
        width = max(320, self.store.settings.viewer_window_width)
        height = max(240, self.store.settings.viewer_window_height)
        self.resize(width, height)
        if self.store.settings.viewer_window_x >= 0 and self.store.settings.viewer_window_y >= 0:
            self.move(self.store.settings.viewer_window_x, self.store.settings.viewer_window_y)

    def save_view_window_geometry(self) -> None:
        if not self.store.settings.viewer_save_window_pos or self.isFullScreen():
            return
        geometry = self.normalGeometry()
        self.store.settings.viewer_window_x = geometry.x()
        self.store.settings.viewer_window_y = geometry.y()
        self.store.settings.viewer_window_width = geometry.width()
        self.store.settings.viewer_window_height = geometry.height()
        self.store.save_settings()

    def apply_view_auto_window_size(self) -> None:
        if (
            self.image_pixmap.isNull()
            or self.isFullScreen()
            or not self.store.settings.viewer_resize_window_to_image
        ):
            return
        chrome_padding = QSize(24, self.menuBar().height() + self.toolbar.height() + self.status.height() + 24)
        desired = self.image_pixmap.size() + chrome_padding
        screen = self.screen() or QApplication.primaryScreen()
        available = screen.availableGeometry() if screen else self.geometry()
        width = min(max(320, desired.width()), available.width())
        height = min(max(240, desired.height()), available.height())
        self.resize(width, height)
        if self.store.settings.viewer_center_window_auto_size:
            frame = self.frameGeometry()
            frame.moveCenter(available.center())
            self.move(frame.topLeft())

    def snap_cursor_to_view_mode_button(self) -> None:
        action = self.view_actions.get("browse")
        widget = self.toolbar.widgetForAction(action) if action else None
        if widget and widget.isVisible():
            QCursor.setPos(widget.mapToGlobal(widget.rect().center()))

    def snap_cursor_to_browse_mode_button(self) -> None:
        widget = self.toolbar.widgetForAction(self.view_mode_action)
        if widget and widget.isVisible():
            QCursor.setPos(widget.mapToGlobal(widget.rect().center()))

    def render_view_image(self) -> None:
        if self.image_pixmap.isNull():
            self.stop_view_gif_movie()
            self.view_label.setPixmap(QPixmap())
            self.view_label.setText("Cannot load image")
            return
        source = self.current_view_source_pixmap()
        size = source.size() * self.image_zoom
        if self.should_animate_current_view_gif():
            self.start_view_gif_movie(size)
            return
        self.stop_view_gif_movie()
        scaled = source.scaled(size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.view_label.setPixmap(scaled)
        self.update_view_pan_cursor()

    def should_animate_current_view_gif(self) -> bool:
        path = self.current_view_path()
        return bool(
            path
            and self.view_source_rect.isNull()
            and not self.store.settings.display_disable_gif_animation
            and is_animated_gif(path)
        )

    def start_view_gif_movie(self, size: QSize) -> None:
        path = self.current_view_path()
        if not path:
            return
        scaled_size = QSize(max(1, int(size.width())), max(1, int(size.height())))
        if self.gif_movie is None:
            self.gif_movie = QMovie(str(path))
            self.view_label.setMovie(self.gif_movie)
        self.gif_movie.setScaledSize(scaled_size)
        self.view_label.setText("")
        if self.gif_movie.state() != QMovie.MovieState.Running:
            self.gif_movie.start()
        self.update_view_pan_cursor()

    def stop_view_gif_movie(self) -> None:
        if self.gif_movie is not None:
            self.gif_movie.stop()
            self.gif_movie = None
        self.view_label.setMovie(None)
        self.update_view_pan_cursor()

    def fit_view_image(self) -> None:
        if self.image_pixmap.isNull():
            return
        self.clear_view_selection()
        source = self.current_view_source_pixmap()
        available = self.view_label.size() - QSize(12, 12)
        fit_zoom = min(available.width() / source.width(), available.height() / source.height())
        self.image_zoom = fit_zoom if self.store.settings.viewer_zoom_to_fit else min(fit_zoom, 1.0)
        self.view_label.reset_pan()
        self.render_view_image()

    def set_view_zoom(self, zoom: float) -> None:
        self.clear_view_selection()
        self.store.settings.viewer_fit_window = False
        self.image_zoom = max(0.05, min(zoom, 8.0))
        self.render_view_image()

    def update_view_pan_cursor(self, position: QPoint | None = None) -> None:
        if self.mode != "view":
            self.view_label.setCursor(Qt.CursorShape.ArrowCursor)
            return
        if self.view_panning:
            self.view_label.setCursor(Qt.CursorShape.ClosedHandCursor)
            return
        position = position if position is not None else self.view_label.mapFromGlobal(QCursor.pos())
        if self.view_label.can_pan() and self.view_label.pixmap_rect().contains(position):
            self.view_label.setCursor(Qt.CursorShape.OpenHandCursor)
        else:
            self.view_label.setCursor(Qt.CursorShape.ArrowCursor)

    def current_view_source_pixmap(self) -> QPixmap:
        if not self.view_source_rect.isNull():
            return self.image_pixmap.copy(self.view_source_rect)
        return self.image_pixmap

    def current_displayed_pixmap_rect(self) -> QRect:
        return self.view_label.pixmap_rect()

    def label_selection_to_source_rect(self, label_rect: QRect) -> QRect:
        displayed = self.current_displayed_pixmap_rect()
        source = self.current_view_source_pixmap()
        if displayed.isNull() or source.isNull():
            return QRect()
        clipped = label_rect.normalized().intersected(displayed)
        if clipped.width() < 4 or clipped.height() < 4:
            return QRect()
        scale_x = source.width() / displayed.width()
        scale_y = source.height() / displayed.height()
        x = int((clipped.left() - displayed.left()) * scale_x)
        y = int((clipped.top() - displayed.top()) * scale_y)
        width = max(1, int(clipped.width() * scale_x))
        height = max(1, int(clipped.height() * scale_y))
        rect = QRect(x, y, width, height).intersected(QRect(0, 0, source.width(), source.height()))
        if not self.view_source_rect.isNull():
            rect.translate(self.view_source_rect.topLeft())
        return rect.intersected(QRect(0, 0, self.image_pixmap.width(), self.image_pixmap.height()))

    def clear_view_selection(self) -> None:
        self.view_selecting = False
        self.view_selection_start = QPoint()
        self.view_selection_rect = QRect()
        self.view_label.clear_selection_rect()

    def reset_temporary_view_zoom(self, render: bool = True) -> None:
        self.clear_view_selection()
        if self.view_source_rect.isNull():
            return
        self.view_source_rect = QRect()
        if not render:
            self.image_zoom = self.view_zoom_before_selection
            return
        if self.store.settings.viewer_fit_window:
            self.fit_view_image()
        else:
            self.image_zoom = self.view_zoom_before_selection
            self.render_view_image()

    def zoom_to_view_selection(self) -> None:
        source_rect = self.label_selection_to_source_rect(self.view_selection_rect)
        self.clear_view_selection()
        if source_rect.isNull():
            return
        self.view_zoom_before_selection = self.image_zoom
        self.view_source_rect = source_rect
        available = self.view_label.size() - QSize(12, 12)
        self.image_zoom = min(available.width() / source_rect.width(), available.height() / source_rect.height())
        self.render_view_image()

    def next_view_image(self) -> None:
        if not self.image_files:
            return
        self.reset_temporary_view_zoom(render=False)
        if self.store.settings.slide_sequence == "reverse":
            self.previous_view_image()
            return
        if self.store.settings.slide_sequence == "random" and len(self.image_files) > 1:
            next_index = random.randrange(len(self.image_files))
            while next_index == self.image_index:
                next_index = random.randrange(len(self.image_files))
            self.image_index = next_index
        elif self.image_index + 1 >= len(self.image_files) and not self.store.settings.slide_wrap:
            self.slide_timer.stop()
            return
        else:
            self.image_index = (self.image_index + 1) % len(self.image_files)
        self.load_view_image()

    def previous_view_image(self) -> None:
        if not self.image_files:
            return
        self.reset_temporary_view_zoom(render=False)
        if self.image_index == 0 and not self.store.settings.slide_wrap:
            self.slide_timer.stop()
            return
        self.image_index = (self.image_index - 1) % len(self.image_files)
        self.load_view_image()

    def go_to_view_image(self, index: int) -> None:
        if not self.image_files:
            return
        self.reset_temporary_view_zoom(render=False)
        self.image_index = max(0, min(index, len(self.image_files) - 1))
        self.load_view_image()

    def scroll_view_images(self, steps: int) -> None:
        if not self.image_files or steps == 0:
            return
        self.reset_temporary_view_zoom(render=False)
        self.image_index = (self.image_index + steps) % len(self.image_files)
        self.load_view_image()

    def toggle_fullscreen(self) -> None:
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    def wheelEvent(self, event) -> None:
        if self.mode == "view":
            delta = event.angleDelta().y()
            if delta:
                steps = max(1, abs(delta) // 120)
                direction = -1 if delta > 0 else 1
                self.scroll_view_images(direction * steps)
                event.accept()
                return
        super().wheelEvent(event)

    def eventFilter(self, watched, event) -> bool:
        if watched is self.view_label and self.mode == "view":
            if event.type() == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
                position = event.position().toPoint()
                if not self.view_selection_rect.isNull():
                    if self.view_selection_rect.contains(position):
                        self.zoom_to_view_selection()
                    else:
                        self.clear_view_selection()
                    event.accept()
                    return True
                if self.view_label.can_pan() and self.view_label.pixmap_rect().contains(position):
                    self.view_panning = True
                    self.view_pan_last_pos = position
                    self.update_view_pan_cursor(position)
                    event.accept()
                    return True
                self.view_selecting = True
                self.view_selection_start = position
                self.view_selection_rect = QRect(self.view_selection_start, self.view_selection_start)
                event.accept()
                return True
            if event.type() == QEvent.Type.MouseMove and self.view_panning:
                position = event.position().toPoint()
                self.view_label.pan_by(position - self.view_pan_last_pos)
                self.view_pan_last_pos = position
                event.accept()
                return True
            if event.type() == QEvent.Type.MouseMove and not self.view_selecting:
                self.update_view_pan_cursor(event.position().toPoint())
            if event.type() == QEvent.Type.MouseMove and self.view_selecting:
                self.view_selection_rect = QRect(self.view_selection_start, event.position().toPoint()).normalized()
                self.view_label.set_selection_rect(self.view_selection_rect)
                event.accept()
                return True
            if event.type() == QEvent.Type.MouseButtonRelease and event.button() == Qt.MouseButton.LeftButton and self.view_panning:
                self.view_panning = False
                self.update_view_pan_cursor(event.position().toPoint())
                event.accept()
                return True
            if event.type() == QEvent.Type.MouseButtonRelease and event.button() == Qt.MouseButton.LeftButton and self.view_selecting:
                self.view_selecting = False
                self.view_selection_rect = QRect(self.view_selection_start, event.position().toPoint()).normalized()
                if self.view_selection_rect.width() < 4 or self.view_selection_rect.height() < 4:
                    self.clear_view_selection()
                else:
                    self.view_label.set_selection_rect(self.view_selection_rect)
                event.accept()
                return True
            if event.type() == QEvent.Type.MouseButtonDblClick:
                self.reset_temporary_view_zoom(render=True)
                self.exit_view_mode()
                event.accept()
                return True
            if event.type() == QEvent.Type.Wheel:
                self.reset_temporary_view_zoom(render=False)
                self.wheelEvent(event)
                return event.isAccepted()
            if event.type() == QEvent.Type.KeyPress:
                self.keyPressEvent(event)
                return event.isAccepted()
            if event.type() == QEvent.Type.Leave and not self.view_panning:
                self.update_view_pan_cursor(QPoint(-1, -1))
        return super().eventFilter(watched, event)

    def keyPressEvent(self, event) -> None:
        if self.mode == "view":
            if event.key() in (Qt.Key.Key_Plus, Qt.Key.Key_Equal):
                self.reset_temporary_view_zoom(render=True)
                self.set_view_zoom(self.image_zoom * 1.25)
                event.accept()
                return
            if event.key() == Qt.Key.Key_Minus:
                self.reset_temporary_view_zoom(render=True)
                self.set_view_zoom(self.image_zoom / 1.25)
                event.accept()
                return
            if event.key() == Qt.Key.Key_0:
                self.reset_temporary_view_zoom(render=False)
                self.view_source_rect = QRect()
                self.set_view_zoom(1.0)
                event.accept()
                return
            if event.key() == Qt.Key.Key_Escape:
                self.reset_temporary_view_zoom(render=True)
                self.exit_view_mode()
                event.accept()
                return
            if event.key() == Qt.Key.Key_Home:
                self.reset_temporary_view_zoom(render=False)
                self.go_to_view_image(0)
                event.accept()
                return
            if event.key() == Qt.Key.Key_End:
                self.reset_temporary_view_zoom(render=False)
                self.go_to_view_image(len(self.image_files) - 1)
                event.accept()
                return
        super().keyPressEvent(event)

    def rotate_view_image(self, degrees: int) -> None:
        path = self.current_view_path()
        if not path:
            return
        try:
            rotate_image(path, degrees)
            self.load_view_image()
        except Exception as exc:
            QMessageBox.warning(self, "Rotate", str(exc))

    def flip_view_image(self, direction: str) -> None:
        path = self.current_view_path()
        if not path:
            return
        try:
            flip_image(path, direction)
            self.load_view_image()
        except Exception as exc:
            QMessageBox.warning(self, "Flip", str(exc))

    def toggle_main_slideshow(self) -> None:
        if self.slide_timer.isActive():
            self.slide_timer.stop()
        else:
            self.slide_timer.start(self.store.settings.slide_delay_ms)

    def copy_view_path(self) -> None:
        path = self.current_view_path()
        if path:
            QApplication.clipboard().setText(str(path))

    def print_view_image(self) -> None:
        if self.image_pixmap.isNull():
            return
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        if QPrintDialog(printer, self).exec() == QDialog.DialogCode.Accepted:
            from PyQt6.QtGui import QPainter

            painter = QPainter(printer)
            rect = painter.viewport()
            scaled = self.image_pixmap.scaled(rect.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            point = QPoint((rect.width() - scaled.width()) // 2, (rect.height() - scaled.height()) // 2)
            painter.drawPixmap(point, scaled)
            painter.end()

    def open_view_containing_folder(self) -> None:
        path = self.current_view_path()
        if path:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))

    def show_view_mode_context_menu(self, position: QPoint) -> None:
        if self.mode != "view":
            return
        self.reset_temporary_view_zoom(render=True)
        menu = QMenu(self)
        for name in ["browse", "previous", "next", "slideshow", "fullscreen"]:
            menu.addAction(self.view_actions[name])
        menu.addSeparator()
        for name in ["zoom_in", "zoom_out", "actual_size", "fit_image"]:
            menu.addAction(self.view_actions[name])
        menu.addSeparator()
        for name in ["rotate_left", "rotate_right", "flip_horizontal", "flip_vertical"]:
            menu.addAction(self.view_actions[name])
        menu.addSeparator()
        for name in ["copy_path", "print", "open_folder", "options"]:
            menu.addAction(self.view_actions[name])
        menu.exec(self.view_label.mapToGlobal(position))

    def open_external(self, path: Path) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def open_selected_external(self) -> None:
        for path in self.selected_paths():
            self.open_external(path)

    def open_with(self) -> None:
        paths = self.selected_paths()
        if not paths:
            return
        command, ok = QInputDialog.getText(self, "Open With", "Command:")
        if ok and command:
            try:
                argv = shlex.split(command)
            except ValueError as exc:
                QMessageBox.warning(self, "Open With", str(exc))
                return
            if not argv:
                return
            for path in paths:
                subprocess.Popen([*argv, str(path)])

    def focus_browser(self) -> None:
        self.active_browse_widget().setFocus()

    def thumbnail_view(self) -> None:
        self.store.settings.view_mode = "thumbnails"
        self.store.save_settings()
        self.apply_browse_mode()

    def large_icon_view(self) -> None:
        self.store.settings.view_mode = "large_icons"
        self.store.save_settings()
        self.apply_browse_mode()

    def small_icon_view(self) -> None:
        self.store.settings.view_mode = "small_icons"
        self.store.save_settings()
        self.apply_browse_mode()

    def compact_view(self) -> None:
        self.store.settings.view_mode = "list"
        self.store.save_settings()
        self.apply_browse_mode()

    def details_view(self) -> None:
        self.store.settings.view_mode = "details"
        self.store.save_settings()
        self.apply_browse_mode()

    def toggle_hidden(self) -> None:
        self.store.settings.show_hidden = self.hidden_action.isChecked()
        self.store.save_settings()
        self.refresh()

    def new_folder(self) -> None:
        name, ok = QInputDialog.getText(self, "New Folder", "Folder name:")
        if ok and name:
            (self.current_dir / name).mkdir(exist_ok=False)
            self.refresh()

    def copy_files(self) -> None:
        self.set_file_clipboard(self.selected_paths(), cut=False)
        self.clipboard_cut = False

    def cut_files(self) -> None:
        self.set_file_clipboard(self.selected_paths(), cut=True)
        self.clipboard_cut = True

    def paste_files(self) -> None:
        paths, cut = self.file_clipboard_contents()
        if not paths:
            return
        pasted = False
        for src in paths:
            if not src.exists():
                continue
            dst = self.resolve_duplicate_target(src, self.current_dir / src.name, move=cut)
            if dst:
                copy_or_move_path(src, dst, cut)
                pasted = True
        if pasted:
            if cut:
                QApplication.clipboard().clear()
                self.clipboard_paths = []
                self.clipboard_cut = False
            self.refresh()

    def set_file_clipboard(self, paths: list[Path], cut: bool = False) -> None:
        paths = [path for path in paths if path.exists()]
        if not paths:
            return
        mime = QMimeData()
        urls = [QUrl.fromLocalFile(str(path)) for path in paths]
        mime.setUrls(urls)
        mime.setText("\n".join(str(path) for path in paths))
        mime.setData("application/x-kde-cutselection", QByteArray(b"1" if cut else b"0"))
        gnome_lines = ["cut" if cut else "copy", *[url.toString() for url in urls]]
        mime.setData("x-special/gnome-copied-files", QByteArray("\n".join(gnome_lines).encode("utf-8")))
        QApplication.clipboard().setMimeData(mime)
        self.clipboard_paths = paths
        self.clipboard_cut = cut

    def file_clipboard_contents(self) -> tuple[list[Path], bool]:
        mime = QApplication.clipboard().mimeData()
        paths: list[Path] = []
        cut = False
        if mime.hasFormat("x-special/gnome-copied-files"):
            lines = bytes(mime.data("x-special/gnome-copied-files")).decode("utf-8", errors="replace").splitlines()
            if lines:
                cut = lines[0].strip().lower() == "cut"
                paths.extend(Path(QUrl(line).toLocalFile()) for line in lines[1:] if QUrl(line).isLocalFile())
        if not paths and mime.hasUrls():
            paths.extend(Path(url.toLocalFile()) for url in mime.urls() if url.isLocalFile())
        if mime.hasFormat("application/x-kde-cutselection"):
            cut = bytes(mime.data("application/x-kde-cutselection")).strip() == b"1"
        return paths, cut

    def delete_files(self) -> None:
        paths = self.selected_paths()
        if not paths:
            return
        response = QMessageBox.question(self, "Delete", f"Delete {len(paths)} selected item(s)?")
        if response != QMessageBox.StandardButton.Yes:
            return
        for path in paths:
            delete_path(path)
        self.refresh()

    def copy_or_move_to(self, move: bool) -> None:
        paths = self.selected_paths()
        if not paths:
            return
        dest = QFileDialog.getExistingDirectory(self, "Destination folder", str(self.current_dir))
        if not dest:
            return
        for src in paths:
            target = self.resolve_duplicate_target(src, Path(dest) / src.name, move=move)
            if target:
                copy_or_move_path(src, target, move)
        self.refresh()

    def resolve_duplicate_target(self, src: Path, target: Path, move: bool = False) -> Path | None:
        if src == target:
            return None if move else unique_destination(target, self.store.settings.auto_rename_separator or "_")
        if not target.exists():
            return target
        action = self.store.settings.duplicate_file_action
        if action == "Overwrite":
            return target
        if action == "Skip":
            return None
        if action == "Auto rename":
            return unique_destination(target, self.store.settings.auto_rename_separator or "_")
        choice = QMessageBox.question(
            self,
            "Replace existing file?",
            f"{target.name} already exists in {target.parent}.\n\nReplace it?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return target if choice == QMessageBox.StandardButton.Yes else None

    def rename_file(self) -> None:
        path = self.selected_path()
        if not path:
            return
        name, ok = QInputDialog.getText(self, "Rename", "New name:", text=path.name)
        if ok and name and name != path.name:
            path.rename(path.with_name(name))
            self.refresh()

    def describe_file(self) -> None:
        path = self.selected_path()
        if not path:
            return
        dialog = DescriptionDialog(self, path.name, self.store.descriptions.get(str(path), ""))
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.store.descriptions[str(path)] = dialog.text()
            self.store.save_descriptions()
            self.refresh()

    def add_favorite(self) -> None:
        path = str(self.current_dir)
        if path not in self.store.favorites:
            self.store.favorites.append(path)
            self.store.save_favorites()
            self.populate_favorites_menu()
            self.populate_favorites_list()

    def populate_favorites_menu(self) -> None:
        if not hasattr(self, "favorites_menu"):
            return
        self.favorites_menu.clear()
        if not self.store.favorites:
            empty = QAction("(empty)", self)
            empty.setEnabled(False)
            self.favorites_menu.addAction(empty)
            return
        for fav in self.store.favorites:
            action = QAction(fav, self)
            action.triggered.connect(lambda checked=False, p=fav: self.change_dir(Path(p)))
            self.favorites_menu.addAction(action)
        self.populate_favorites_list()

    def populate_favorites_list(self) -> None:
        if not hasattr(self, "favorites_list"):
            return
        self.favorites_list.clear()
        if not self.store.favorites:
            item = QListWidgetItem("(no favorites yet)")
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            self.favorites_list.addItem(item)
            return
        for fav in self.store.favorites:
            item = QListWidgetItem(Path(fav).name or fav)
            item.setToolTip(fav)
            item.setData(Qt.ItemDataRole.UserRole, fav)
            self.favorites_list.addItem(item)

    def on_favorite_item_activated(self, item: QListWidgetItem) -> None:
        path = item.data(Qt.ItemDataRole.UserRole)
        if path:
            self.change_dir(Path(path))

    def show_favorites_context_menu(self, position: QPoint) -> None:
        item = self.favorites_list.itemAt(position)
        if not item or not item.data(Qt.ItemDataRole.UserRole):
            return
        self.favorites_list.setCurrentItem(item)
        menu = QMenu(self)
        open_action = QAction("Open", self)
        open_action.triggered.connect(lambda: self.on_favorite_item_activated(item))
        menu.addAction(open_action)
        menu.addAction(self.remove_favorite_action)
        menu.exec(self.favorites_list.mapToGlobal(position))

    def show_browser_context_menu(self, position: QPoint) -> None:
        if self.mode != "browse":
            return
        menu = QMenu(self)
        for action in [self.open_action, self.view_mode_action]:
            menu.addAction(action)
        menu.addSeparator()
        for action in [self.copy_action, self.cut_action, self.paste_action, self.rename_action, self.delete_action]:
            menu.addAction(action)
        menu.addSeparator()
        for action in [self.copy_to_action, self.move_to_action, self.describe_action, self.add_favorite_action]:
            menu.addAction(action)
        menu.addSeparator()
        for action in [self.refresh_action, self.options_action]:
            menu.addAction(action)
        widget = self.sender() if isinstance(self.sender(), QWidget) else self.active_browse_widget()
        menu.exec(widget.mapToGlobal(position))

    def remove_selected_favorite(self) -> None:
        item = self.favorites_list.currentItem()
        if not item:
            return
        path = item.data(Qt.ItemDataRole.UserRole)
        if not path:
            return
        self.store.favorites = [fav for fav in self.store.favorites if fav != path]
        self.store.save_favorites()
        self.populate_favorites_menu()
        self.populate_favorites_list()

    def print_selected(self) -> None:
        path = self.selected_path()
        if not path or not is_image(path):
            QMessageBox.information(self, "Print", "Select an image to print.")
            return
        viewer = ViewerWindow(self.store, [path], path)
        viewer.print_image()

    def convert_files(self) -> None:
        paths = [p for p in self.selected_paths() if p.is_file() and is_image(p)]
        if not paths:
            QMessageBox.information(self, "Convert", "Select image files to convert.")
            return
        dialog = ConvertDialog(self, len(paths))
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        fmt = dialog.target.currentText()
        suffix = {"JPEG": ".jpg", "TIFF": ".tif"}.get(fmt, f".{fmt.lower()}")
        dest = Path(dialog.dest.text()) if dialog.dest.text() else None
        progress = QProgressDialog("Converting images...", "Cancel", 0, len(paths), self)
        for i, path in enumerate(paths, 1):
            progress.setValue(i - 1)
            if progress.wasCanceled():
                break
            out = (dest or path.parent) / f"{path.stem}{suffix}"
            try:
                convert_image(path, out, fmt)
            except Exception as exc:
                QMessageBox.warning(self, "Convert", f"{path.name}: {exc}")
        progress.setValue(len(paths))
        self.refresh()

    def generate_listing(self) -> None:
        out = self.current_dir / "file-listing.txt"
        lines = ["Name\tSize\tImage Properties\tDescription"]
        for path in self.visible_entries():
            lines.append(
                f"{path.name}\t{'' if path.is_dir() else file_size_text(path)}\t{image_properties(path)}\t{self.store.descriptions.get(str(path), '')}"
            )
        out.write_text("\n".join(lines), encoding="utf-8")
        QMessageBox.information(self, "Generate file listing", f"Wrote {out}")

    def batch_rename(self) -> None:
        paths = [p for p in self.selected_paths() if p.is_file()]
        if not paths:
            return
        dialog = BatchRenameDialog(self, len(paths))
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            start = int(dialog.start.text())
            pad = int(dialog.pad.text())
        except ValueError:
            QMessageBox.warning(self, "Batch Rename", "Start number and digits must be numbers.")
            return
        pattern = dialog.pattern.text() or "image_##"
        for offset, path in enumerate(paths):
            number = str(start + offset).zfill(pad)
            stem = re.sub(r"#+", number, pattern, count=1) if "#" in pattern else f"{pattern}{number}"
            path.rename(path.with_name(stem + path.suffix.lower()))
        self.refresh()

    def jpeg_rotate(self) -> None:
        paths = [p for p in self.selected_paths() if p.suffix.lower() in {".jpg", ".jpeg"}]
        if not paths:
            QMessageBox.information(self, "JPEG Rotate", "Select JPEG images first.")
            return
        choice, ok = QInputDialog.getItem(self, "JPEG Rotate", "Operation:", ["Rotate right", "Rotate left", "Flip horizontal", "Flip vertical"], 0, False)
        if not ok:
            return
        for path in paths:
            if choice == "Rotate right":
                rotate_image(path, 90)
            elif choice == "Rotate left":
                rotate_image(path, -90)
            elif choice == "Flip horizontal":
                flip_image(path, "horizontal")
            else:
                flip_image(path, "vertical")
        self.refresh()

    def options(self) -> None:
        dialog = OptionsDialog(self, self.store.settings)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            dialog.apply()
            self.store.save_settings()
            self.apply_settings()
            if self.mode == "view":
                self.load_view_image()
            else:
                self.refresh()

    def help_contents(self) -> None:
        text = (
            "ACDSee Classic Help\n\n"
            "Browse window:\n"
            "- Use the folder tree or path field to open directories.\n"
            "- Double-click folders to enter them and images to open the viewer.\n"
            "- File, Edit, View, Tools, and Help menus mirror the captured ACDSee32 structure where practical.\n\n"
            "Linux translations:\n"
            "- Shell/Open With use xdg/KDE application handling or a user-entered command.\n"
            "- Descriptions are stored in a JSON sidecar under ~/.config/acdsee-classic.\n"
            "- Favorites are Linux paths, not Windows shell folders.\n\n"
            "Viewer:\n"
            "- Mouse wheel and PageUp/PageDown move through images. Home/End jump to the first/last image. + zooms in, - zooms out, 0 returns to no zoom, F5 starts a slide show, F11 toggles full screen."
        )
        QMessageBox.information(self, "Contents", text)

    def help_shortcuts(self) -> None:
        QMessageBox.information(
            self,
            "Keyboard",
            "Enter/Open: open selected\nF2: rename\nF5: refresh or slideshow in viewer\nF8: browse\nF11: details/fullscreen\nHome/End: first/last image in viewer\n+/-/0: zoom in/out/no zoom\nDelete: delete\nCtrl+O: options",
        )

    def about(self) -> None:
        QMessageBox.about(
            self,
            f"About {APP_NAME}",
            f"{APP_NAME}\n\nA Linux/KDE PyQt6 port prototype inspired by ACDSee32.\nConfiguration: {self.store.root}",
        )


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    window = MainWindow()
    window.show()
    if os.environ.get("ACDSEE_SMOKE_TEST") == "1":
        QTimer.singleShot(250, app.quit)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
