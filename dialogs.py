from dataclasses import asdict

from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QSlider,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from settings import COLOR_SCHEMES, Settings


class DescriptionDialog(QDialog):
    def __init__(self, parent, filename: str, current: str) -> None:
        super().__init__(parent)
        self.setWindowTitle("Describe")
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"Description for {filename}:"))
        self.editor = QPlainTextEdit(current)
        self.editor.setMinimumSize(420, 180)
        layout.addWidget(self.editor)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def text(self) -> str:
        return self.editor.toPlainText().strip()


class OptionsDialog(QDialog):
    def __init__(self, parent, settings: Settings) -> None:
        super().__init__(parent)
        self.setWindowTitle("Options")
        self.settings = settings
        self.checks: dict[str, list[QCheckBox]] = {}
        self.combos: dict[str, list[QComboBox]] = {}
        self.radios: dict[str, list[QRadioButton]] = {}
        self.spins: dict[str, list[QSpinBox]] = {}
        self.lines: dict[str, list[QLineEdit]] = {}
        self.sliders: dict[str, QSlider] = {}
        self.defaults_requested = False
        layout = QVBoxLayout(self)
        tabs = QTabWidget()
        tabs.addTab(self.browser_tab(), "Browser")
        tabs.addTab(self.file_list_tab(), "File List")
        tabs.addTab(self.thumbnails_tab(), "Thumbnails")
        tabs.addTab(self.viewer_tab(), "Viewer")
        tabs.addTab(self.slide_show_tab(), "Slide Show")
        tabs.addTab(self.display_tab(), "Display")
        tabs.addTab(self.filing_tab(), "Filing")
        tabs.addTab(self.misc_tab(), "Miscellaneous")
        layout.addWidget(tabs)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.defaults_button = buttons.addButton("Save defaults", QDialogButtonBox.ButtonRole.ResetRole)
        self.defaults_button.clicked.connect(self.save_defaults)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def checkbox(self, name: str, text: str) -> QCheckBox:
        box = QCheckBox(text)
        box.setChecked(bool(getattr(self.settings, name)))
        self.checks.setdefault(name, []).append(box)
        box.toggled.connect(lambda checked, key=name, source=box: self.sync_checkboxes(key, source, checked))
        return box

    def sync_checkboxes(self, name: str, source: QCheckBox, checked: bool) -> None:
        for box in self.checks.get(name, []):
            if box is source:
                continue
            box.blockSignals(True)
            box.setChecked(checked)
            box.blockSignals(False)

    def combo(self, name: str, values: list[str]) -> QComboBox:
        combo = QComboBox()
        combo.addItems(values)
        index = combo.findText(str(getattr(self.settings, name)))
        combo.setCurrentIndex(max(0, index))
        self.combos.setdefault(name, []).append(combo)
        return combo

    def spin(self, name: str, minimum: int, maximum: int, step: int = 1, suffix: str = "") -> QSpinBox:
        spin = QSpinBox()
        spin.setRange(minimum, maximum)
        spin.setSingleStep(step)
        spin.setSuffix(suffix)
        spin.setValue(int(getattr(self.settings, name)))
        self.spins.setdefault(name, []).append(spin)
        return spin

    def line(self, name: str) -> QLineEdit:
        edit = QLineEdit(str(getattr(self.settings, name)))
        self.lines.setdefault(name, []).append(edit)
        return edit

    def radio_group(self, name: str, values: list[str]) -> QGroupBox:
        group = QGroupBox()
        layout = QVBoxLayout(group)
        buttons = []
        current = str(getattr(self.settings, name))
        for value in values:
            button = QRadioButton(value)
            button.setProperty("value", value)
            button.setChecked(value == current)
            layout.addWidget(button)
            buttons.append(button)
        self.radios[name] = buttons
        return group

    def add_box(self, title: str, widgets: list[QWidget]) -> QGroupBox:
        group = QGroupBox(title)
        layout = QVBoxLayout(group)
        for widget in widgets:
            layout.addWidget(widget)
        return group

    def browser_tab(self) -> QWidget:
        tab = QWidget()
        grid = QGridLayout(tab)
        grid.addWidget(
            self.add_box(
                "Interface",
                [
                    self.checkbox("show_toolbar", "Show Toolbar"),
                    self.checkbox("show_statusbar", "Show Status Bar"),
                    self.checkbox("show_menu", "Show Menu"),
                    self.checkbox("show_path_box", "Show Path Box"),
                    self.checkbox("show_folder_tree", "Show Folder Tree"),
                    self.checkbox("show_shortcuts", "Show Shortcuts"),
                    self.checkbox("show_preview", "Show Preview"),
                ],
            ),
            0,
            0,
        )
        grid.addWidget(
            self.radio_group("window_save_mode", ["Save window size", "Save window size and position", "Don't save size or position"]),
            0,
            1,
        )
        grid.addWidget(
            self.add_box(
                "Recently used folders",
                [
                    self.checkbox("start_most_recent_folder", "Start in most recently used folder"),
                    self.checkbox("save_recent_folders", "Save recently used folders list"),
                ],
            ),
            1,
            1,
        )
        grid.addWidget(self.add_box("", [self.checkbox("viewer_show_full_path", "Show full path in title bar")]), 1, 0)
        grid.addWidget(self.add_box("Click-to-edit", [self.checkbox("single_click_edit_name", "Single-click to edit file name"), self.checkbox("double_click_edit_description", "Double-click to edit description")]), 2, 1)
        return tab

    def file_list_tab(self) -> QWidget:
        tab = QWidget()
        grid = QGridLayout(tab)
        visible = self.add_box("Visible items", [self.checkbox("hide_non_images", "Hide non-images"), self.checkbox("show_hidden", "Show hidden files"), QLabel("Show local drives")])
        display = self.add_box(
            "Display",
            [
                self.checkbox("use_system_icons", "Use system icons"),
                self.checkbox("column_auto_width", "Column auto-width"),
                self.checkbox("show_gridlines", "Show grid lines"),
                self.checkbox("full_row_select", "Full row select"),
                self.checkbox("show_file_sizes_kb", "Show file sizes in KB"),
                QLabel("Highlight image files:"),
                self.combo("highlight_image_files", ["Multiple colors", "Single color", "None"]),
            ],
        )
        reading = self.add_box("Reading image information", [self.combo("reading_image_information", ["Only on fixed disks", "Always", "Never"]), self.checkbox("cache_description", "Cache description")])
        preview = self.add_box("Preview", [QLabel("Automatic delay:"), self.spin("slide_delay_ms", 500, 60000, 500, " ms"), QLabel("Size:"), self.combo("preview_position", ["left", "bottom"]), self.checkbox("show_tooltips", "Play WAV files")])
        quick = self.add_box("Auto/quick refresh", [QLabel("Enable auto-refresh"), QLabel("Automatically select new files"), self.combo("duplicate_file_action", ["Place new files at bottom", "Ask", "Overwrite", "Auto rename"])])
        grid.addWidget(visible, 0, 0)
        grid.addWidget(display, 1, 0)
        grid.addWidget(reading, 0, 1)
        grid.addWidget(preview, 1, 1)
        grid.addWidget(quick, 2, 1)
        return tab

    def thumbnails_tab(self) -> QWidget:
        tab = QWidget()
        grid = QGridLayout(tab)
        size_box = QGroupBox("Thumbnail size")
        form = QFormLayout(size_box)
        form.addRow("Width:", self.spin("thumbnail_width", 48, 512, 8))
        form.addRow("Height:", self.spin("thumbnail_height", 48, 512, 8))
        form.addRow("Border size:", self.spin("thumbnail_border", 0, 48, 1))
        cache_box = self.add_box("Caching", [self.checkbox("thumbnail_cache_enabled", "Enable thumbnail caching"), QLabel("In file:"), self.line("thumbnail_cache_file"), self.combo("thumbnail_cache_compression", ["Low", "Medium", "High"])])
        info_box = self.add_box("Information displayed", [self.checkbox("thumbnail_info_file_size", "File size"), self.checkbox("thumbnail_info_dimensions", "Image dimensions")])
        items_box = self.add_box("Items shown", [self.checkbox("thumbnail_items_all_files", "All files (not just images)"), self.checkbox("thumbnail_items_folders", "Folders")])
        grid.addWidget(size_box, 0, 0, 3, 1)
        grid.addWidget(cache_box, 0, 1)
        grid.addWidget(info_box, 1, 1)
        grid.addWidget(items_box, 2, 1)
        return tab

    def viewer_tab(self) -> QWidget:
        tab = QWidget()
        grid = QGridLayout(tab)
        grid.addWidget(self.add_box("Show/Hide", [self.checkbox("show_toolbar", "Show toolbar"), self.checkbox("show_statusbar", "Show status bar"), self.checkbox("show_menu", "Show menu"), self.checkbox("viewer_show_full_path", "Show full image file path")]), 0, 0)
        grid.addWidget(self.add_box("Auto image size", [self.checkbox("viewer_fit_window", "Shrink to fit window/screen"), self.checkbox("viewer_zoom_to_fit", "Zoom to fit window/screen")]), 1, 0)
        grid.addWidget(self.add_box("Window Attributes", [self.checkbox("viewer_fullscreen", "Full-screen"), self.checkbox("viewer_hide_mouse_fullscreen", "Hide mouse cursor in full-screen")]), 0, 1)
        grid.addWidget(
            self.add_box(
                "Window position",
                [
                    self.checkbox("viewer_resize_window_to_image", "Change window size to fit image"),
                    self.checkbox("viewer_center_window_auto_size", "Center window when auto-sizing"),
                    self.checkbox("viewer_snap_cursor_to_buttons", "Snap cursor to buttons"),
                    self.checkbox("viewer_save_window_pos", "Automatically save window pos."),
                ],
            ),
            1,
            1,
        )
        grid.addWidget(self.add_box("", [self.checkbox("viewer_all_images_in_folder", "View all images in folder"), self.checkbox("viewer_exit_after_delete_move", "Exit after delete/move")]), 2, 0, 1, 2)
        return tab

    def slide_show_tab(self) -> QWidget:
        tab = QWidget()
        grid = QGridLayout(tab)
        grid.addWidget(self.radio_group("slide_sequence", ["forward", "reverse", "random"]), 0, 0)
        timed = QGroupBox("Timed (automatic) slide show")
        form = QFormLayout(timed)
        form.addRow("Delay:", self.spin("slide_delay_ms", 500, 60000, 500, " ms"))
        form.addRow(self.checkbox("slide_delay_until_decoded", "Delay flip until next image is fully decoded"))
        form.addRow("Auto-start:", self.combo("startup_files", ["For Browser's slide show commands", "Never", "When entering View Mode"]))
        grid.addWidget(timed, 0, 1)
        grid.addWidget(self.add_box("", [self.checkbox("slide_wrap", "Wrap around"), self.checkbox("slide_read_ahead", "Read ahead (decode next image in advance)"), self.checkbox("slide_cache_behind", "Cache behind")]), 1, 0, 1, 2)
        return tab

    def display_tab(self) -> QWidget:
        tab = QWidget()
        grid = QGridLayout(tab)
        appearance = QGroupBox("Appearance")
        form = QFormLayout(appearance)
        form.addRow("Color scheme:", self.combo("color_scheme", COLOR_SCHEMES))
        grid.addWidget(self.add_box("View mode dithering", [QLabel("8-bit: 1-pass Ordered / Floyd-Steinberg"), QLabel("16-bit: None / Ordered")]), 0, 0)
        grid.addWidget(self.add_box("Browse mode dithering", [QLabel("8-bit: 1-pass Ordered / Floyd-Steinberg"), QLabel("16-bit: None / Ordered")]), 0, 1)
        grid.addWidget(appearance, 1, 0)
        grid.addWidget(self.add_box("Compatibility", [self.checkbox("display_use_device_bitmaps", "Use device-dependent bitmaps"), self.checkbox("display_top_down_bitmaps", "Use top-down bitmaps")]), 2, 0)
        grid.addWidget(self.add_box("Miscellaneous", [self.checkbox("display_gamma_enabled", "Enable gamma correction"), self.spin("display_gamma", 10, 400, 5), self.checkbox("display_disable_gif_animation", "Disable GIF animation")]), 1, 1)
        return tab

    def filing_tab(self) -> QWidget:
        tab = QWidget()
        grid = QGridLayout(tab)
        grid.addWidget(self.add_box("File delete", [self.checkbox("delete_no_confirmation", "No confirmation"), self.checkbox("always_confirm_folder_delete", "Always confirm folder delete"), self.checkbox("dont_use_recycle_bin", "Don't use recycle bin")]), 0, 0)
        grid.addWidget(self.add_box("Description Files", [self.checkbox("description_hidden_attribute", "Set hidden attribute"), self.checkbox("description_oem_conversion", "OEM (DOS) conversion")]), 0, 1)
        grid.addWidget(self.add_box("Move/Copy duplicate files", [self.combo("duplicate_file_action", ["Ask", "Overwrite", "Auto rename", "Skip"]), self.checkbox("duplicate_skip_identical", "Skip when identical"), QLabel("Auto-rename separator:"), self.line("auto_rename_separator")]), 1, 0)
        return tab

    def misc_tab(self) -> QWidget:
        tab = QWidget()
        grid = QGridLayout(tab)
        grid.addWidget(self.radio_group("startup_files", ["Replace images in list", "Add images to list", "Images in new window"]), 0, 0)
        grid.addWidget(self.radio_group("dropped_files", ["Replace images in list", "Add images to list"]), 0, 1)
        grid.addWidget(self.add_box("", [self.checkbox("show_print_setup_before_printing", "Show print setup before printing"), self.checkbox("show_version_in_title", "Show version in window title"), self.checkbox("show_tooltips", "Show tool tips"), self.checkbox("show_info_tips", "Show info tips")]), 1, 0)
        grid.addWidget(self.add_box("Photo-CD", [QLabel("Max resolution:"), self.combo("photo_cd_resolution", ["BASE (768x512)", "BASE/4 (384x256)", "4BASE (1536x1024)", "16BASE (3072x2048)"]), QPushButton("Set File Associations...")]), 1, 1)
        return tab

    def pick_startup(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Startup folder", self.startup.text())
        if path:
            self.startup.setText(path)

    def apply(self) -> None:
        if self.defaults_requested:
            return
        for name, boxes in self.checks.items():
            setattr(self.settings, name, boxes[-1].isChecked())
        for name, combos in self.combos.items():
            setattr(self.settings, name, combos[-1].currentText())
        for name, spins in self.spins.items():
            setattr(self.settings, name, spins[-1].value())
        for name, edits in self.lines.items():
            setattr(self.settings, name, edits[-1].text())
        for name, buttons in self.radios.items():
            for button in buttons:
                if button.isChecked():
                    setattr(self.settings, name, button.property("value"))
                    break

    def save_defaults(self) -> None:
        self.defaults_requested = True
        defaults = Settings()
        for key, value in asdict(defaults).items():
            if hasattr(self.settings, key):
                setattr(self.settings, key, value)
        self.accept()


class BatchRenameDialog(QDialog):
    def __init__(self, parent, count: int) -> None:
        super().__init__(parent)
        self.setWindowTitle("Batch Rename")
        layout = QFormLayout(self)
        self.pattern = QLineEdit("image_##")
        self.start = QLineEdit("1")
        self.pad = QLineEdit("2")
        layout.addRow(QLabel(f"Rename {count} selected file(s). Use # marks for numbering."))
        layout.addRow("Pattern:", self.pattern)
        layout.addRow("Start number:", self.start)
        layout.addRow("Minimum digits:", self.pad)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)


class ConvertDialog(QDialog):
    def __init__(self, parent, count: int) -> None:
        super().__init__(parent)
        self.setWindowTitle("Convert")
        layout = QFormLayout(self)
        self.target = QComboBox()
        self.target.addItems(["JPEG", "PNG", "BMP", "GIF", "TIFF", "WEBP"])
        self.dest = QLineEdit("")
        browse = QPushButton("Browse...")
        browse.clicked.connect(self.pick_dest)
        row = QHBoxLayout()
        row.addWidget(self.dest)
        row.addWidget(browse)
        layout.addRow(QLabel(f"Convert {count} selected image(s). Empty destination writes beside originals."))
        layout.addRow("Output format:", self.target)
        layout.addRow("Destination folder:", row)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def pick_dest(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Destination folder")
        if path:
            self.dest.setText(path)
