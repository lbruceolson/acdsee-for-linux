import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

from PyQt6.QtGui import QAction, QKeySequence


APP_NAME = "ACDSee Modern"
CONFIG_PROFILE = "acdsee-modern-v1"
COLOR_SCHEMES = [
    "Modern Studio",
    "Modern Graphite",
    "Classic",
    "Windows 95",
    "Windows Modern",
    "Light",
    "Dark",
    "Slate",
    "High Contrast",
]


def color_scheme_stylesheet(name: str) -> str:
    if name == "Modern Studio":
        return """
            QMainWindow, QDialog, QWidget {
                background: #f4f7f8;
                color: #202326;
                font-size: 10pt;
            }
            QMenuBar {
                background: #f4f7f8;
                color: #202326;
                padding: 2px 6px;
                border-bottom: 1px solid #cfd8dc;
            }
            QMenuBar::item {
                background: transparent;
                padding: 5px 9px;
                border-radius: 5px;
            }
            QMenuBar::item:selected {
                background: #e2efed;
                color: #17362f;
            }
            QMenu {
                background: #ffffff;
                color: #202326;
                border: 1px solid #c5d0d3;
                padding: 6px;
            }
            QMenu::item {
                padding: 6px 24px 6px 24px;
                border-radius: 5px;
            }
            QMenu::item:selected {
                background: #176b5b;
                color: #ffffff;
            }
            QToolBar {
                background: #e7edf0;
                spacing: 5px;
                padding: 5px;
                border-top: 1px solid #ffffff;
                border-bottom: 1px solid #c8d2d6;
            }
            QToolButton {
                background: transparent;
                color: #202326;
                border: 1px solid transparent;
                border-radius: 6px;
                padding: 5px;
            }
            QToolButton:hover {
                background: #ffffff;
                border-color: #c3ced2;
            }
            QToolButton:pressed {
                background: #d6ebe8;
                border-color: #6ea89b;
            }
            QStatusBar {
                background: #e7edf0;
                color: #4f5a5e;
                border-top: 1px solid #c8d2d6;
            }
            QSplitter::handle {
                background: #cfd8dc;
            }
            QTreeView, QTableWidget, QListWidget, QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
                background: #ffffff;
                color: #202326;
                border: 1px solid #c5d0d3;
                border-radius: 6px;
                selection-background-color: #176b5b;
                selection-color: #ffffff;
            }
            QTreeView::item, QListWidget::item, QTableWidget::item {
                padding: 4px;
            }
            QTreeView::item:hover, QListWidget::item:hover, QTableWidget::item:hover {
                background: #edf5f4;
            }
            QTreeView::item:selected, QListWidget::item:selected, QTableWidget::item:selected {
                background: #176b5b;
                color: #ffffff;
            }
            QTableWidget {
                alternate-background-color: #f1f5f6;
                gridline-color: #d6e0e3;
            }
            QHeaderView::section {
                background: #e1e8eb;
                color: #303436;
                padding: 6px 8px;
                border: 0;
                border-right: 1px solid #c8d2d6;
                border-bottom: 1px solid #c8d2d6;
            }
            QLineEdit {
                padding: 6px 8px;
            }
            QPushButton {
                background: #ffffff;
                color: #202326;
                border: 1px solid #b9c5ca;
                border-radius: 6px;
                padding: 6px 14px;
            }
            QPushButton:hover {
                background: #edf5f4;
                border-color: #6ea89b;
            }
            QPushButton:pressed {
                background: #d6ebe8;
                border-color: #176b5b;
            }
            QComboBox {
                padding: 5px 8px;
            }
            QComboBox::drop-down {
                width: 22px;
                border-left: 1px solid #c5d0d3;
            }
            QTabWidget::pane {
                background: #f4f7f8;
                border: 1px solid #c8d2d6;
                border-radius: 6px;
            }
            QTabBar::tab {
                background: #e1e8eb;
                color: #303436;
                padding: 7px 14px;
                border: 1px solid #c8d2d6;
                border-bottom: 0;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #ffffff;
                color: #17362f;
            }
            QGroupBox {
                border: 1px solid #c8d2d6;
                border-radius: 6px;
                margin-top: 12px;
                padding: 12px 8px 8px 8px;
                background: #f9fbfc;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
                color: #4d5a5f;
            }
            QScrollBar:vertical, QScrollBar:horizontal {
                background: #e7edf0;
                border: 0;
                margin: 0;
            }
            QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
                background: #aab8be;
                border-radius: 5px;
                min-height: 24px;
                min-width: 24px;
            }
            QScrollBar::handle:hover {
                background: #176b5b;
            }
            QScrollBar::add-line, QScrollBar::sub-line {
                width: 0;
                height: 0;
            }
        """
    if name == "Modern Graphite":
        return """
            QMainWindow, QDialog, QWidget {
                background: #22252a;
                color: #f0eee8;
                font-size: 10pt;
            }
            QMenuBar, QToolBar, QStatusBar {
                background: #2c3036;
                color: #f0eee8;
                border-bottom: 1px solid #3d4249;
            }
            QMenuBar::item {
                background: transparent;
                padding: 5px 9px;
                border-radius: 5px;
            }
            QMenuBar::item:selected {
                background: #3a4b47;
                color: #ffffff;
            }
            QMenu {
                background: #2c3036;
                color: #f0eee8;
                border: 1px solid #505760;
                padding: 6px;
            }
            QMenu::item {
                padding: 6px 24px 6px 24px;
                border-radius: 5px;
            }
            QMenu::item:selected {
                background: #d08c45;
                color: #111316;
            }
            QToolBar {
                spacing: 5px;
                padding: 5px;
            }
            QToolButton {
                background: transparent;
                color: #f0eee8;
                border: 1px solid transparent;
                border-radius: 6px;
                padding: 5px;
            }
            QToolButton:hover {
                background: #383d45;
                border-color: #59616c;
            }
            QToolButton:pressed {
                background: #d08c45;
                color: #111316;
            }
            QStatusBar {
                border-top: 1px solid #3d4249;
                color: #c9c3b8;
            }
            QSplitter::handle {
                background: #3d4249;
            }
            QTreeView, QTableWidget, QListWidget, QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
                background: #17191d;
                color: #f0eee8;
                border: 1px solid #4a5058;
                border-radius: 6px;
                selection-background-color: #d08c45;
                selection-color: #111316;
            }
            QTreeView::item, QListWidget::item, QTableWidget::item {
                padding: 4px;
            }
            QTreeView::item:hover, QListWidget::item:hover, QTableWidget::item:hover {
                background: #2f3838;
            }
            QTableWidget {
                alternate-background-color: #1d2025;
                gridline-color: #393e46;
            }
            QHeaderView::section {
                background: #30353c;
                color: #f0eee8;
                padding: 6px 8px;
                border: 0;
                border-right: 1px solid #444a52;
                border-bottom: 1px solid #444a52;
            }
            QLineEdit {
                padding: 6px 8px;
            }
            QPushButton {
                background: #30353c;
                color: #f0eee8;
                border: 1px solid #59616c;
                border-radius: 6px;
                padding: 6px 14px;
            }
            QPushButton:hover {
                background: #3a414a;
                border-color: #d08c45;
            }
            QPushButton:pressed {
                background: #d08c45;
                color: #111316;
            }
            QTabWidget::pane {
                border: 1px solid #444a52;
                border-radius: 6px;
            }
            QTabBar::tab {
                background: #30353c;
                color: #f0eee8;
                padding: 7px 14px;
                border: 1px solid #444a52;
                border-bottom: 0;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #17191d;
                color: #d08c45;
            }
            QGroupBox {
                border: 1px solid #444a52;
                border-radius: 6px;
                margin-top: 12px;
                padding: 12px 8px 8px 8px;
                background: #252930;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
                color: #d08c45;
            }
        """
    if name == "Windows 95":
        return """
            QMainWindow { background: #008080; color: #000000; }
            QDialog, QWidget { background: #c0c0c0; color: #000000; }
            QMenuBar, QMenu, QToolBar, QStatusBar {
                background: #c0c0c0; color: #000000; border-top: 1px solid #ffffff; border-left: 1px solid #ffffff;
                border-right: 1px solid #404040; border-bottom: 1px solid #404040;
            }
            QMenuBar::item { background: transparent; padding: 2px 6px; }
            QMenuBar::item:selected, QMenu::item:selected { background: #000080; color: #ffffff; }
            QTreeView, QTableWidget, QListWidget, QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
                background: #ffffff; color: #000000; selection-background-color: #000080; selection-color: #ffffff;
                border-top: 1px solid #808080; border-left: 1px solid #808080;
                border-right: 1px solid #ffffff; border-bottom: 1px solid #ffffff;
            }
            QHeaderView::section {
                background: #c0c0c0; color: #000000; padding: 3px;
                border-top: 1px solid #ffffff; border-left: 1px solid #ffffff;
                border-right: 1px solid #404040; border-bottom: 1px solid #404040;
            }
            QPushButton {
                background: #c0c0c0; color: #000000; padding: 3px 14px;
                border-top: 1px solid #ffffff; border-left: 1px solid #ffffff;
                border-right: 2px solid #404040; border-bottom: 2px solid #404040;
            }
            QPushButton:pressed {
                border-top: 2px solid #404040; border-left: 2px solid #404040;
                border-right: 1px solid #ffffff; border-bottom: 1px solid #ffffff;
            }
            QComboBox::drop-down {
                background: #c0c0c0;
                border-top: 1px solid #ffffff; border-left: 1px solid #ffffff;
                border-right: 1px solid #404040; border-bottom: 1px solid #404040;
            }
            QTabWidget::pane { border: 1px solid #808080; background: #c0c0c0; }
            QTabBar::tab {
                background: #c0c0c0; color: #000000; padding: 4px 10px;
                border-top: 1px solid #ffffff; border-left: 1px solid #ffffff;
                border-right: 1px solid #404040; border-bottom: 1px solid #808080;
            }
            QTabBar::tab:selected { border-bottom: 1px solid #c0c0c0; }
            QGroupBox {
                border-top: 1px solid #808080; border-left: 1px solid #808080;
                border-right: 1px solid #ffffff; border-bottom: 1px solid #ffffff;
                margin-top: 8px; padding-top: 8px;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 3px; }
        """
    if name == "Windows Modern":
        return """
            QMainWindow { background: #007c78; color: #101010; }
            QDialog, QWidget { background: #c7c9c9; color: #101010; }
            QMenuBar, QMenu, QToolBar, QStatusBar {
                background: #c7c9c9; color: #101010; border-top: 1px solid #f7f8f8; border-left: 1px solid #f7f8f8;
                border-right: 1px solid #6c7070; border-bottom: 1px solid #6c7070;
            }
            QMenuBar::item { background: transparent; padding: 3px 7px; }
            QMenuBar::item:selected, QMenu::item:selected { background: #071a78; color: #ffffff; }
            QTreeView, QTableWidget, QListWidget, QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
                background: #fbfbfb; color: #101010; selection-background-color: #071a78; selection-color: #ffffff;
                border-top: 1px solid #7f8585; border-left: 1px solid #7f8585;
                border-right: 1px solid #f5f6f6; border-bottom: 1px solid #f5f6f6;
            }
            QHeaderView::section {
                background: #d7d9d9; color: #101010; padding: 4px;
                border-top: 1px solid #fbfbfb; border-left: 1px solid #fbfbfb;
                border-right: 1px solid #6c7070; border-bottom: 1px solid #6c7070;
            }
            QPushButton {
                background: #d1d3d3; color: #101010; padding: 4px 14px;
                border-top: 1px solid #fbfbfb; border-left: 1px solid #fbfbfb;
                border-right: 2px solid #656a6a; border-bottom: 2px solid #656a6a;
            }
            QPushButton:pressed {
                border-top: 2px solid #656a6a; border-left: 2px solid #656a6a;
                border-right: 1px solid #fbfbfb; border-bottom: 1px solid #fbfbfb;
            }
            QComboBox::drop-down {
                background: #d1d3d3;
                border-top: 1px solid #fbfbfb; border-left: 1px solid #fbfbfb;
                border-right: 1px solid #656a6a; border-bottom: 1px solid #656a6a;
            }
            QTabWidget::pane { border: 1px solid #7f8585; background: #c7c9c9; }
            QTabBar::tab {
                background: #c7c9c9; color: #101010; padding: 4px 11px;
                border-top: 1px solid #fbfbfb; border-left: 1px solid #fbfbfb;
                border-right: 1px solid #656a6a; border-bottom: 1px solid #7f8585;
            }
            QTabBar::tab:selected { background: #d4d6d6; border-bottom: 1px solid #d4d6d6; }
            QGroupBox {
                border-top: 1px solid #7f8585; border-left: 1px solid #7f8585;
                border-right: 1px solid #f5f6f6; border-bottom: 1px solid #f5f6f6;
                margin-top: 8px; padding-top: 8px;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 3px; }
        """
    if name == "Light":
        return """
            QMainWindow, QDialog, QWidget { background: #f7f7f4; color: #202020; }
            QMenuBar, QMenu, QToolBar, QStatusBar { background: #ecebe5; color: #202020; }
            QTreeView, QTableWidget, QListWidget, QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
                background: #ffffff; color: #202020; selection-background-color: #2f6db3; selection-color: #ffffff;
            }
            QHeaderView::section { background: #e2e0d8; color: #202020; padding: 4px; border: 1px solid #b9b6aa; }
            QPushButton { background: #e7e5dd; color: #202020; border: 1px solid #aaa69a; padding: 4px 10px; }
            QGroupBox { border: 1px solid #b9b6aa; margin-top: 8px; padding-top: 8px; }
            QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 3px; }
        """
    if name == "Dark":
        return """
            QMainWindow, QDialog, QWidget { background: #202124; color: #f0f0f0; }
            QMenuBar, QMenu, QToolBar, QStatusBar { background: #2b2d31; color: #f0f0f0; }
            QTreeView, QTableWidget, QListWidget, QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
                background: #151619; color: #f0f0f0; selection-background-color: #4c7fd9; selection-color: #ffffff;
            }
            QHeaderView::section { background: #303238; color: #f0f0f0; padding: 4px; border: 1px solid #4a4d55; }
            QPushButton { background: #303238; color: #f0f0f0; border: 1px solid #5b5e66; padding: 4px 10px; }
            QGroupBox { border: 1px solid #4a4d55; margin-top: 8px; padding-top: 8px; }
            QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 3px; }
        """
    if name == "Slate":
        return """
            QMainWindow, QDialog, QWidget { background: #26313a; color: #f2efe6; }
            QMenuBar, QMenu, QToolBar, QStatusBar { background: #1d262d; color: #f2efe6; }
            QTreeView, QTableWidget, QListWidget, QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
                background: #11181d; color: #f2efe6; selection-background-color: #b56f38; selection-color: #ffffff;
            }
            QHeaderView::section { background: #33414b; color: #f2efe6; padding: 4px; border: 1px solid #596773; }
            QPushButton { background: #33414b; color: #f2efe6; border: 1px solid #687681; padding: 4px 10px; }
            QGroupBox { border: 1px solid #596773; margin-top: 8px; padding-top: 8px; }
            QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 3px; }
        """
    if name == "High Contrast":
        return """
            QMainWindow, QDialog, QWidget { background: #000000; color: #ffffff; }
            QMenuBar, QMenu, QToolBar, QStatusBar { background: #000000; color: #ffffff; border: 1px solid #ffffff; }
            QTreeView, QTableWidget, QListWidget, QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
                background: #000000; color: #ffffff; selection-background-color: #ffff00; selection-color: #000000;
                border: 1px solid #ffffff;
            }
            QHeaderView::section { background: #000000; color: #ffffff; padding: 4px; border: 1px solid #ffffff; }
            QPushButton { background: #000000; color: #ffffff; border: 1px solid #ffffff; padding: 4px 10px; }
            QGroupBox { border: 1px solid #ffffff; margin-top: 8px; padding-top: 8px; }
            QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 3px; }
        """
    return ""


def apply_shortcut(action: QAction, shortcut) -> None:
    if not shortcut:
        return
    if isinstance(shortcut, (list, tuple)):
        action.setShortcuts([QKeySequence(value) if isinstance(value, str) else value for value in shortcut])
        return
    action.setShortcut(shortcut)


@dataclass
class Settings:
    show_toolbar: bool = True
    show_statusbar: bool = True
    show_menu: bool = True
    show_path_box: bool = True
    show_folder_tree: bool = True
    show_favorites: bool = True
    show_shortcuts: bool = False
    show_hidden: bool = False
    hide_non_images: bool = False
    show_preview: bool = True
    preview_position: str = "left"
    startup_path: str = str(Path.home())
    viewer_fit_window: bool = True
    viewer_zoom_to_fit: bool = True
    viewer_show_full_path: bool = False
    viewer_fullscreen: bool = False
    viewer_hide_mouse_fullscreen: bool = False
    viewer_resize_window_to_image: bool = True
    viewer_center_window_auto_size: bool = True
    viewer_snap_cursor_to_buttons: bool = True
    viewer_save_window_pos: bool = True
    viewer_window_x: int = -1
    viewer_window_y: int = -1
    viewer_window_width: int = 980
    viewer_window_height: int = 700
    viewer_all_images_in_folder: bool = True
    viewer_exit_after_delete_move: bool = False
    slide_delay_ms: int = 3000
    slide_sequence: str = "forward"
    slide_wrap: bool = True
    slide_read_ahead: bool = True
    slide_cache_behind: bool = True
    slide_delay_until_decoded: bool = True
    reading_image_information: str = "Only on fixed disks"
    cache_description: bool = False
    use_system_icons: bool = True
    column_auto_width: bool = False
    show_gridlines: bool = True
    full_row_select: bool = True
    show_file_sizes_kb: bool = True
    highlight_image_files: str = "Multiple colors"
    thumbnail_width: int = 110
    thumbnail_height: int = 82
    thumbnail_border: int = 8
    thumbnail_cache_enabled: bool = False
    thumbnail_cache_file: str = str(Path.home() / ".cache" / "acdsee-classic" / "thumbs.db")
    thumbnail_cache_compression: str = "Medium"
    thumbnail_info_file_size: bool = False
    thumbnail_info_dimensions: bool = True
    thumbnail_items_all_files: bool = False
    thumbnail_items_folders: bool = True
    display_use_device_bitmaps: bool = False
    display_top_down_bitmaps: bool = True
    display_gamma_enabled: bool = False
    display_gamma: int = 120
    display_disable_gif_animation: bool = False
    color_scheme: str = "Modern Studio"
    delete_no_confirmation: bool = False
    always_confirm_folder_delete: bool = True
    dont_use_recycle_bin: bool = False
    duplicate_file_action: str = "Ask"
    duplicate_skip_identical: bool = False
    auto_rename_separator: str = "_"
    description_hidden_attribute: bool = True
    description_oem_conversion: bool = False
    startup_files: str = "Add images to list"
    dropped_files: str = "Add images to list"
    show_print_setup_before_printing: bool = True
    show_version_in_title: bool = False
    show_tooltips: bool = True
    show_info_tips: bool = True
    photo_cd_resolution: str = "BASE (768x512)"
    window_save_mode: str = "Save window size and position"
    start_most_recent_folder: bool = True
    save_recent_folders: bool = True
    single_click_edit_name: bool = True
    double_click_edit_description: bool = True
    view_mode: str = "details"
    sort_column: int = 0
    sort_ascending: bool = True


class AppStore:
    def __init__(self) -> None:
        self.root = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / CONFIG_PROFILE
        self.root.mkdir(parents=True, exist_ok=True)
        self.settings_path = self.root / "settings.json"
        self.favorites_path = self.root / "favorites.json"
        self.descriptions_path = self.root / "descriptions.json"
        self.settings = self.load_settings()
        self.favorites = self.load_json(self.favorites_path, [])
        self.descriptions = self.load_json(self.descriptions_path, {})

    def load_json(self, path: Path, default):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return default

    def save_json(self, path: Path, value) -> None:
        path.write_text(json.dumps(value, indent=2, sort_keys=True), encoding="utf-8")

    def load_settings(self) -> Settings:
        data = self.load_json(self.settings_path, {})
        base = asdict(Settings())
        base.update({k: v for k, v in data.items() if k in base})
        return Settings(**base)

    def save_settings(self) -> None:
        self.save_json(self.settings_path, asdict(self.settings))

    def save_favorites(self) -> None:
        self.save_json(self.favorites_path, self.favorites)

    def save_descriptions(self) -> None:
        self.save_json(self.descriptions_path, self.descriptions)
