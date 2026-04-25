from PyQt6.QtCore import QSize, Qt
from PyQt6.QtWidgets import QLabel, QListWidget, QTableWidget


class ImageLabel(QLabel):
    def __init__(self) -> None:
        super().__init__()
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMinimumSize(200, 160)
        self.setStyleSheet("background: #202020; color: #e8e8e8;")


class FileListTable(QTableWidget):
    def wheelEvent(self, event) -> None:
        delta = event.angleDelta().y()
        if delta == 0:
            super().wheelEvent(event)
            return
        scrollbar = self.verticalScrollBar()
        steps = max(1, abs(delta) // 120)
        direction = -1 if delta > 0 else 1
        scrollbar.setValue(scrollbar.value() + direction * steps)
        event.accept()


class ThumbnailList(QListWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setViewMode(QListWidget.ViewMode.IconMode)
        self.setMovement(QListWidget.Movement.Static)
        self.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.setWrapping(True)
        self.setWordWrap(True)
        self.setUniformItemSizes(False)
        self.setSpacing(8)
        self.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.setVerticalScrollMode(QListWidget.ScrollMode.ScrollPerPixel)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

    def apply_icon_layout(self, width: int, height: int, border: int, compact: bool = False) -> None:
        icon_width = max(32, width)
        icon_height = max(24, height)
        text_pad = 34 if compact else 44
        self.setIconSize(QSize(icon_width, icon_height))
        self.setGridSize(QSize(icon_width + border * 2 + 28, icon_height + border * 2 + text_pad))

    def wheelEvent(self, event) -> None:
        delta = event.angleDelta().y()
        if delta == 0:
            super().wheelEvent(event)
            return
        scrollbar = self.verticalScrollBar()
        steps = max(1, abs(delta) // 120)
        direction = -1 if delta > 0 else 1
        scrollbar.setValue(scrollbar.value() + direction * steps * 24)
        event.accept()
