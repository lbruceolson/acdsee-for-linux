from pathlib import Path

from PyQt6.QtCore import QEvent, QPoint, QSize, Qt, QTimer, QUrl
from PyQt6.QtGui import QAction, QCursor, QDesktopServices, QIcon, QKeySequence, QMovie, QPixmap
from PyQt6.QtPrintSupport import QPrintDialog, QPrinter
from PyQt6.QtWidgets import QApplication, QDialog, QFileDialog, QMainWindow, QMenu, QMessageBox, QToolBar

from image_ops import flip_image, is_animated_gif, is_image, rotate_image
from settings import APP_NAME, AppStore, apply_shortcut
from widgets import ImageLabel


class ViewerWindow(QMainWindow):
    def __init__(self, store: AppStore, files: list[Path], current: Path) -> None:
        super().__init__()
        self.store = store
        self.files = [p for p in files if is_image(p)]
        self.index = self.files.index(current) if current in self.files else 0
        self.zoom = 1.0
        self.pixmap = QPixmap()
        self.gif_movie: QMovie | None = None
        self.is_panning = False
        self.pan_last_pos = QPoint()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.next_image)
        self.image_label = ImageLabel()
        self.image_label.setMouseTracking(True)
        self.image_label.installEventFilter(self)
        self.setCentralWidget(self.image_label)
        self.viewer_actions: dict[str, QAction] = {}
        self.make_menus()
        self.make_toolbar()
        self.image_label.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.image_label.customContextMenuRequested.connect(self.show_view_context_menu)
        self.resize(980, 700)
        self.load_current()

    def make_menus(self) -> None:
        file_menu = self.menuBar().addMenu("&File")
        self.add_viewer_action("open", file_menu, "&Open...", QKeySequence.StandardKey.Open, self.open_file, "document-open")
        self.add_viewer_action("print", file_menu, "&Print...", QKeySequence.StandardKey.Print, self.print_image, "document-print")
        self.add_viewer_action("close", file_menu, "E&xit", QKeySequence.StandardKey.Close, self.close, "window-close")
        edit_menu = self.menuBar().addMenu("&Edit")
        self.add_viewer_action("copy_path", edit_menu, "Copy &path", None, self.copy_path, "edit-copy")
        self.add_viewer_action("rotate_left", edit_menu, "Rotate &left", "Ctrl+L", lambda: self.rotate(-90), "object-rotate-left")
        self.add_viewer_action("rotate_right", edit_menu, "Rotate &right", "Ctrl+R", lambda: self.rotate(90), "object-rotate-right")
        self.add_viewer_action("flip_horizontal", edit_menu, "&Flip horizontal", "Ctrl+H", lambda: self.flip("horizontal"), "object-flip-horizontal")
        self.add_viewer_action("flip_vertical", edit_menu, "Flip &vertical", "Ctrl+J", lambda: self.flip("vertical"), "object-flip-vertical")
        view_menu = self.menuBar().addMenu("&View")
        self.add_viewer_action("next", view_menu, "&Next", Qt.Key.Key_PageDown, self.next_image, "go-next")
        self.add_viewer_action("previous", view_menu, "&Previous", Qt.Key.Key_PageUp, self.previous_image, "go-previous")
        self.add_viewer_action("fullscreen", view_menu, "&Full screen", Qt.Key.Key_F11, self.toggle_fullscreen, "view-fullscreen")
        zoom_menu = self.menuBar().addMenu("&Zoom")
        self.add_viewer_action("zoom_in", zoom_menu, "Zoom &in", ["+", "="], lambda: self.set_zoom(self.zoom * 1.25), "zoom-in")
        self.add_viewer_action("zoom_out", zoom_menu, "Zoom &out", "-", lambda: self.set_zoom(self.zoom / 1.25), "zoom-out")
        self.add_viewer_action("actual_size", zoom_menu, "&No Zoom", "0", lambda: self.set_zoom(1.0), "zoom-original")
        self.add_viewer_action("fit_image", zoom_menu, "&Fit image", "Ctrl+0", self.fit_image, "zoom-fit-best")
        tools_menu = self.menuBar().addMenu("&Tools")
        self.add_viewer_action("slideshow", tools_menu, "&Slide show", Qt.Key.Key_F5, self.toggle_slideshow, "media-playback-start")
        self.add_viewer_action("open_folder", tools_menu, "Open containing &folder", None, self.open_containing_folder, "folder-open")
        help_menu = self.menuBar().addMenu("&Help")
        self.add_viewer_action("about", help_menu, "&About ACDSee...", None, self.about, "help-about")

    def add_viewer_action(self, name: str, menu: QMenu, text, shortcut, slot, icon_name: str | None = None) -> QAction:
        icon = QIcon.fromTheme(icon_name) if icon_name else QIcon()
        action = QAction(icon, text, self)
        apply_shortcut(action, shortcut)
        action.triggered.connect(slot)
        menu.addAction(action)
        self.viewer_actions[name] = action
        return action

    def make_toolbar(self) -> None:
        self.toolbar = QToolBar("Toolbar")
        self.toolbar.setIconSize(QSize(18, 18))
        self.addToolBar(self.toolbar)
        for name in [
            "open",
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
            self.toolbar.addAction(self.viewer_actions[name])
        self.toolbar.setVisible(self.store.settings.show_toolbar)

    def show_view_context_menu(self, position: QPoint) -> None:
        menu = QMenu(self)
        for name in ["previous", "next", "slideshow", "fullscreen"]:
            menu.addAction(self.viewer_actions[name])
        menu.addSeparator()
        for name in ["zoom_in", "zoom_out", "actual_size", "fit_image"]:
            menu.addAction(self.viewer_actions[name])
        menu.addSeparator()
        for name in ["rotate_left", "rotate_right", "flip_horizontal", "flip_vertical"]:
            menu.addAction(self.viewer_actions[name])
        menu.addSeparator()
        for name in ["copy_path", "print", "open_folder", "close"]:
            menu.addAction(self.viewer_actions[name])
        menu.exec(self.image_label.mapToGlobal(position))

    def current_path(self) -> Path | None:
        if not self.files:
            return None
        return self.files[self.index]

    def load_current(self) -> None:
        path = self.current_path()
        if not path:
            self.image_label.setText("No image")
            return
        self.stop_gif_movie()
        self.pixmap = QPixmap(str(path))
        self.image_label.reset_pan()
        if self.store.settings.viewer_fit_window:
            self.fit_image()
        else:
            self.set_zoom(self.zoom)
        self.setWindowTitle(f"{path.name} - {APP_NAME}")

    def render_pixmap(self) -> None:
        if self.pixmap.isNull():
            self.stop_gif_movie()
            self.image_label.setText("Cannot load image")
            return
        size = self.pixmap.size() * self.zoom
        if self.should_animate_current_gif():
            self.start_gif_movie(size)
            return
        self.stop_gif_movie()
        scaled = self.pixmap.scaled(size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.image_label.setPixmap(scaled)
        self.update_pan_cursor()

    def should_animate_current_gif(self) -> bool:
        path = self.current_path()
        return bool(path and not self.store.settings.display_disable_gif_animation and is_animated_gif(path))

    def start_gif_movie(self, size: QSize) -> None:
        path = self.current_path()
        if not path:
            return
        scaled_size = QSize(max(1, int(size.width())), max(1, int(size.height())))
        if self.gif_movie is None:
            self.gif_movie = QMovie(str(path))
            self.image_label.setMovie(self.gif_movie)
        self.gif_movie.setScaledSize(scaled_size)
        self.image_label.setText("")
        if self.gif_movie.state() != QMovie.MovieState.Running:
            self.gif_movie.start()
        self.update_pan_cursor()

    def stop_gif_movie(self) -> None:
        if self.gif_movie is not None:
            self.gif_movie.stop()
            self.gif_movie = None
        self.image_label.setMovie(None)
        self.update_pan_cursor()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.store.settings.viewer_fit_window:
            self.fit_image()

    def fit_image(self) -> None:
        if self.pixmap.isNull():
            return
        avail = self.image_label.size() - QSize(12, 12)
        self.zoom = min(avail.width() / self.pixmap.width(), avail.height() / self.pixmap.height(), 1.0)
        self.image_label.reset_pan()
        self.render_pixmap()

    def set_zoom(self, zoom: float) -> None:
        self.store.settings.viewer_fit_window = False
        self.zoom = max(0.05, min(zoom, 8.0))
        self.render_pixmap()

    def update_pan_cursor(self, position: QPoint | None = None) -> None:
        if self.is_panning:
            self.image_label.setCursor(Qt.CursorShape.ClosedHandCursor)
            return
        position = position if position is not None else self.image_label.mapFromGlobal(QCursor.pos())
        if self.image_label.can_pan() and self.image_label.pixmap_rect().contains(position):
            self.image_label.setCursor(Qt.CursorShape.OpenHandCursor)
        else:
            self.image_label.setCursor(Qt.CursorShape.ArrowCursor)

    def eventFilter(self, watched, event) -> bool:
        if watched is self.image_label:
            if event.type() == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
                position = event.position().toPoint()
                if self.image_label.can_pan() and self.image_label.pixmap_rect().contains(position):
                    self.is_panning = True
                    self.pan_last_pos = position
                    self.update_pan_cursor(position)
                    event.accept()
                    return True
            if event.type() == QEvent.Type.MouseMove:
                position = event.position().toPoint()
                if self.is_panning:
                    self.image_label.pan_by(position - self.pan_last_pos)
                    self.pan_last_pos = position
                    event.accept()
                    return True
                self.update_pan_cursor(position)
            if event.type() == QEvent.Type.MouseButtonRelease and event.button() == Qt.MouseButton.LeftButton and self.is_panning:
                self.is_panning = False
                self.update_pan_cursor(event.position().toPoint())
                event.accept()
                return True
            if event.type() == QEvent.Type.Leave and not self.is_panning:
                self.update_pan_cursor(QPoint(-1, -1))
        return super().eventFilter(watched, event)

    def next_image(self) -> None:
        if self.files:
            self.index = (self.index + 1) % len(self.files)
            self.load_current()

    def previous_image(self) -> None:
        if self.files:
            self.index = (self.index - 1) % len(self.files)
            self.load_current()

    def rotate(self, degrees: int) -> None:
        path = self.current_path()
        if not path:
            return
        try:
            rotate_image(path, degrees)
            self.load_current()
        except Exception as exc:
            QMessageBox.warning(self, "Rotate", str(exc))

    def flip(self, direction: str) -> None:
        path = self.current_path()
        if not path:
            return
        try:
            flip_image(path, direction)
            self.load_current()
        except Exception as exc:
            QMessageBox.warning(self, "Flip", str(exc))

    def open_file(self) -> None:
        name, _ = QFileDialog.getOpenFileName(self, "Open image", str(Path.home()), "Images (*.jpg *.jpeg *.png *.bmp *.gif *.tif *.tiff *.webp)")
        if name:
            path = Path(name)
            self.files = sorted([p for p in path.parent.iterdir() if is_image(p)], key=lambda p: p.name.lower())
            self.index = self.files.index(path)
            self.load_current()

    def print_image(self) -> None:
        if self.pixmap.isNull():
            return
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        if QPrintDialog(printer, self).exec() == QDialog.DialogCode.Accepted:
            from PyQt6.QtGui import QPainter

            painter = QPainter(printer)
            rect = painter.viewport()
            scaled = self.pixmap.scaled(rect.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            point = QPoint((rect.width() - scaled.width()) // 2, (rect.height() - scaled.height()) // 2)
            painter.drawPixmap(point, scaled)
            painter.end()

    def copy_path(self) -> None:
        path = self.current_path()
        if path:
            QApplication.clipboard().setText(str(path))

    def toggle_fullscreen(self) -> None:
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    def toggle_slideshow(self) -> None:
        if self.timer.isActive():
            self.timer.stop()
        else:
            self.timer.start(self.store.settings.slide_delay_ms)

    def open_containing_folder(self) -> None:
        path = self.current_path()
        if path:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))

    def about(self) -> None:
        QMessageBox.about(self, f"About {APP_NAME}", f"{APP_NAME}\nA Linux/KDE-oriented port inspired by ACDSee32.")
