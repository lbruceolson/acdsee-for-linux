from PyQt6.QtCore import QItemSelectionModel, QPoint, QRect, QSize, Qt
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QLabel, QListWidget, QTableWidget


class ImageLabel(QLabel):
    def __init__(self) -> None:
        super().__init__()
        self.selection_rect = QRect()
        self.pan_offset = QPoint()
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMinimumSize(200, 160)
        self.setStyleSheet("background: #202020; color: #e8e8e8;")

    def setPixmap(self, pixmap) -> None:
        super().setPixmap(pixmap)
        self.pan_offset = self.clamped_pan_offset(self.pan_offset)

    def setMovie(self, movie) -> None:
        super().setMovie(movie)
        self.pan_offset = QPoint()

    def set_selection_rect(self, rect: QRect) -> None:
        self.selection_rect = rect.normalized()
        self.update()

    def clear_selection_rect(self) -> None:
        if self.selection_rect.isNull():
            return
        self.selection_rect = QRect()
        self.update()

    def reset_pan(self) -> None:
        if self.pan_offset == QPoint():
            return
        self.pan_offset = QPoint()
        self.update()

    def pan_by(self, delta: QPoint) -> None:
        new_offset = self.clamped_pan_offset(self.pan_offset + delta)
        if new_offset == self.pan_offset:
            return
        self.pan_offset = new_offset
        self.update()

    def pixmap_rect(self) -> QRect:
        pixmap = self.pixmap()
        if not pixmap or pixmap.isNull():
            return QRect()
        offset = self.clamped_pan_offset(self.pan_offset)
        base_x = (self.width() - pixmap.width()) // 2
        base_y = (self.height() - pixmap.height()) // 2
        return QRect(base_x + offset.x(), base_y + offset.y(), pixmap.width(), pixmap.height())

    def can_pan(self) -> bool:
        pixmap = self.pixmap()
        if not pixmap or pixmap.isNull() or self.movie() is not None:
            return False
        return pixmap.width() > self.width() or pixmap.height() > self.height()

    def clamped_pan_offset(self, offset: QPoint) -> QPoint:
        pixmap = self.pixmap()
        if not pixmap or pixmap.isNull():
            return QPoint()
        return QPoint(
            self.clamped_axis_offset(offset.x(), self.width(), pixmap.width()),
            self.clamped_axis_offset(offset.y(), self.height(), pixmap.height()),
        )

    def clamped_axis_offset(self, offset: int, viewport: int, content: int) -> int:
        if content <= viewport:
            return 0
        centered_left = (viewport - content) // 2
        min_left = viewport - content
        max_left = 0
        left = max(min_left, min(max_left, centered_left + offset))
        return left - centered_left

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.pan_offset = self.clamped_pan_offset(self.pan_offset)

    def paintEvent(self, event) -> None:
        pixmap = self.pixmap()
        if pixmap and not pixmap.isNull() and self.movie() is None:
            painter = QPainter(self)
            painter.fillRect(self.rect(), self.palette().window())
            painter.drawPixmap(self.pixmap_rect().topLeft(), pixmap)
            painter.end()
        else:
            super().paintEvent(event)
        if self.selection_rect.isNull():
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.selection_rect, QColor(35, 120, 210, 48))
        pen = QPen(QColor("#f7fbff"), 1)
        pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.drawRect(self.selection_rect.adjusted(0, 0, -1, -1))
        painter.setPen(QPen(QColor("#1b78d0"), 2))
        painter.drawRect(self.selection_rect.adjusted(1, 1, -2, -2))


class FileListTable(QTableWidget):
    def toggle_current_row_selection(self) -> bool:
        row = self.currentRow()
        if row < 0:
            return False
        model = self.selectionModel()
        if not model:
            return False
        index = self.model().index(row, 0)
        flags = QItemSelectionModel.SelectionFlag.Toggle | QItemSelectionModel.SelectionFlag.Rows
        model.select(index, flags)
        return True

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and event.modifiers() & Qt.KeyboardModifier.AltModifier:
            item = self.itemAt(event.position().toPoint())
            if item:
                self.setCurrentCell(item.row(), item.column())
                self.toggle_current_row_selection()
                event.accept()
                return
        super().mousePressEvent(event)

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_Space and self.toggle_current_row_selection():
            event.accept()
            return
        super().keyPressEvent(event)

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

    def toggle_current_item_selection(self) -> bool:
        item = self.currentItem()
        if not item:
            return False
        item.setSelected(not item.isSelected())
        return True

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and event.modifiers() & Qt.KeyboardModifier.AltModifier:
            item = self.itemAt(event.position().toPoint())
            if item:
                self.setCurrentItem(item)
                item.setSelected(not item.isSelected())
                event.accept()
                return
        super().mousePressEvent(event)

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_Space and self.toggle_current_item_selection():
            event.accept()
            return
        super().keyPressEvent(event)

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
