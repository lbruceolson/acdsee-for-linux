from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap, QPolygonF
from PyQt6.QtWidgets import QFileIconProvider


ICON_SIZE = 64


def _pixmap() -> tuple[QPixmap, QPainter]:
    pixmap = QPixmap(ICON_SIZE, ICON_SIZE)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    return pixmap, painter


def _pen(color: str, width: int = 4) -> QPen:
    pen = QPen(QColor(color), width)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return pen


def _folder_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    fill = QColor("#f2b84b" if not disabled else "#9aa6ac")
    tab = QColor("#ffd779" if not disabled else "#c1c9cd")
    stroke = QColor("#5f3d07" if not disabled else "#647177")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(tab)
    painter.drawRoundedRect(QRectF(9, 15, 21, 12), 4, 4)
    painter.setBrush(fill)
    painter.drawRoundedRect(QRectF(7, 22, 50, 31), 5, 5)
    painter.setPen(_pen("#fff1c5" if not disabled else "#d7dde0", 3))
    painter.drawLine(QPointF(13, 28), QPointF(51, 28))
    painter.end()
    return pixmap


def _document_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    fill = QColor("#ffffff" if not disabled else "#c4ccd0")
    stroke = QColor("#265a70" if not disabled else "#647177")
    accent = QColor("#2f8ab7" if not disabled else "#87949a")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(fill)
    path = QPainterPath()
    path.moveTo(18, 7)
    path.lineTo(40, 7)
    path.lineTo(53, 20)
    path.lineTo(53, 56)
    path.lineTo(18, 56)
    path.closeSubpath()
    painter.drawPath(path)
    painter.drawLine(QPointF(40, 8), QPointF(40, 21))
    painter.drawLine(QPointF(40, 21), QPointF(53, 21))
    painter.setPen(_pen(accent.name(), 4))
    painter.drawLine(QPointF(25, 34), QPointF(46, 34))
    painter.drawLine(QPointF(25, 43), QPointF(42, 43))
    painter.end()
    return pixmap


def _image_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#286078" if not disabled else "#647177")
    sky = QColor("#d9f0ff" if not disabled else "#c4ccd0")
    hill = QColor("#42a85f" if not disabled else "#87949a")
    sun = QColor("#f2b84b" if not disabled else "#aab4b9")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(sky)
    painter.drawRoundedRect(QRectF(9, 12, 46, 39), 5, 5)
    painter.setBrush(hill)
    painter.drawPolygon(QPolygonF([QPointF(13, 47), QPointF(29, 31), QPointF(39, 42), QPointF(48, 34), QPointF(54, 47)]))
    painter.setBrush(sun)
    painter.drawEllipse(QRectF(39, 18, 9, 9))
    painter.end()
    return pixmap


def _trash_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#c83232" if not disabled else "#76848a")
    fill = QColor("#fff2f2" if not disabled else "#c4ccd0")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(fill)
    painter.drawRoundedRect(QRectF(18, 20, 29, 34), 4, 4)
    painter.drawLine(QPointF(15, 17), QPointF(50, 17))
    painter.drawLine(QPointF(25, 10), QPointF(40, 10))
    painter.drawLine(QPointF(27, 27), QPointF(27, 47))
    painter.drawLine(QPointF(37, 27), QPointF(37, 47))
    painter.end()
    return pixmap


def _copy_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#265a70" if not disabled else "#647177")
    fill = QColor("#ffffff" if not disabled else "#c4ccd0")
    accent = QColor("#4aa3c7" if not disabled else "#87949a")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(QColor("#d9f0ff" if not disabled else "#aeb8bd"))
    painter.drawRoundedRect(QRectF(13, 17, 29, 33), 4, 4)
    painter.setBrush(fill)
    painter.drawRoundedRect(QRectF(23, 10, 29, 33), 4, 4)
    painter.setPen(_pen(accent.name(), 3))
    painter.drawLine(QPointF(30, 25), QPointF(45, 25))
    painter.drawLine(QPointF(30, 34), QPointF(42, 34))
    painter.end()
    return pixmap


def _paste_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#265a70" if not disabled else "#647177")
    fill = QColor("#ffffff" if not disabled else "#c4ccd0")
    clip = QColor("#f2b84b" if not disabled else "#9aa6ac")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(fill)
    painter.drawRoundedRect(QRectF(16, 14, 34, 40), 4, 4)
    painter.setBrush(clip)
    painter.drawRoundedRect(QRectF(24, 8, 18, 13), 4, 4)
    painter.drawLine(QPointF(25, 31), QPointF(42, 31))
    painter.drawLine(QPointF(25, 40), QPointF(38, 40))
    painter.end()
    return pixmap


def _scissors_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#c83232" if not disabled else "#76848a")
    painter.setPen(_pen(stroke.name(), 5))
    painter.drawEllipse(QRectF(11, 38, 14, 14))
    painter.drawEllipse(QRectF(39, 38, 14, 14))
    painter.drawLine(QPointF(24, 40), QPointF(48, 13))
    painter.drawLine(QPointF(40, 40), QPointF(16, 13))
    painter.end()
    return pixmap


def _print_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#265a70" if not disabled else "#647177")
    fill = QColor("#ffffff" if not disabled else "#c4ccd0")
    accent = QColor("#4aa3c7" if not disabled else "#87949a")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(fill)
    painter.drawRoundedRect(QRectF(18, 8, 28, 17), 3, 3)
    painter.drawRoundedRect(QRectF(12, 25, 40, 20), 4, 4)
    painter.setBrush(QColor("#d9f0ff" if not disabled else "#aeb8bd"))
    painter.drawRoundedRect(QRectF(19, 38, 26, 17), 3, 3)
    painter.setPen(_pen(accent.name(), 3))
    painter.drawPoint(QPointF(45, 33))
    painter.end()
    return pixmap


def _refresh_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#176b5b" if not disabled else "#76848a")
    painter.setPen(_pen(stroke.name(), 5))
    painter.drawArc(QRectF(14, 14, 36, 36), 30 * 16, 255 * 16)
    painter.drawPolyline(QPolygonF([QPointF(45, 11), QPointF(51, 25), QPointF(36, 23)]))
    painter.end()
    return pixmap


def _arrow_pixmap(direction: str, disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#176b5b" if not disabled else "#76848a")
    fill = QColor("#d6ebe8" if not disabled else "#c4ccd0")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(fill)
    if direction == "left":
        points = [QPointF(14, 32), QPointF(35, 13), QPointF(35, 24), QPointF(52, 24), QPointF(52, 40), QPointF(35, 40), QPointF(35, 51)]
    else:
        points = [QPointF(50, 32), QPointF(29, 13), QPointF(29, 24), QPointF(12, 24), QPointF(12, 40), QPointF(29, 40), QPointF(29, 51)]
    painter.drawPolygon(QPolygonF(points))
    painter.end()
    return pixmap


def _browse_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#176b5b" if not disabled else "#76848a")
    fill = QColor("#ffffff" if not disabled else "#c4ccd0")
    accent = QColor("#f2b84b" if not disabled else "#9aa6ac")
    painter.setPen(_pen(stroke.name(), 5))
    painter.setBrush(fill)
    painter.drawRoundedRect(QRectF(13, 13, 38, 38), 5, 5)
    painter.setPen(_pen(stroke.name(), 3))
    for y in [23, 32, 41]:
        painter.drawLine(QPointF(26, y), QPointF(43, y))
        painter.setBrush(accent)
        painter.drawEllipse(QRectF(18, y - 3, 6, 6))
    painter.end()
    return pixmap


def _zoom_pixmap(kind: str, disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#265a70" if not disabled else "#647177")
    accent = QColor("#176b5b" if not disabled else "#87949a")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(QColor("#ffffff" if not disabled else "#c4ccd0"))
    painter.drawEllipse(QRectF(12, 11, 31, 31))
    painter.drawLine(QPointF(37, 38), QPointF(53, 54))
    painter.setPen(_pen(accent.name(), 4))
    if kind == "in":
        painter.drawLine(QPointF(21, 27), QPointF(34, 27))
        painter.drawLine(QPointF(27.5, 20.5), QPointF(27.5, 33.5))
    elif kind == "out":
        painter.drawLine(QPointF(21, 27), QPointF(34, 27))
    elif kind == "fit":
        painter.drawRect(QRectF(20, 20, 16, 14))
        painter.drawLine(QPointF(17, 17), QPointF(23, 17))
        painter.drawLine(QPointF(17, 17), QPointF(17, 23))
        painter.drawLine(QPointF(38, 17), QPointF(32, 17))
        painter.drawLine(QPointF(38, 17), QPointF(38, 23))
        painter.drawLine(QPointF(17, 37), QPointF(23, 37))
        painter.drawLine(QPointF(17, 37), QPointF(17, 31))
        painter.drawLine(QPointF(38, 37), QPointF(32, 37))
        painter.drawLine(QPointF(38, 37), QPointF(38, 31))
    else:
        painter.drawText(QRectF(18, 17, 20, 20), Qt.AlignmentFlag.AlignCenter, "1")
    painter.end()
    return pixmap


def _fullscreen_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#265a70" if not disabled else "#647177")
    painter.setPen(_pen(stroke.name(), 5))
    painter.drawLine(QPointF(14, 25), QPointF(14, 14))
    painter.drawLine(QPointF(14, 14), QPointF(25, 14))
    painter.drawLine(QPointF(39, 14), QPointF(50, 14))
    painter.drawLine(QPointF(50, 14), QPointF(50, 25))
    painter.drawLine(QPointF(50, 39), QPointF(50, 50))
    painter.drawLine(QPointF(50, 50), QPointF(39, 50))
    painter.drawLine(QPointF(25, 50), QPointF(14, 50))
    painter.drawLine(QPointF(14, 50), QPointF(14, 39))
    painter.end()
    return pixmap


def _play_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#176b5b" if not disabled else "#76848a")
    fill = QColor("#42a85f" if not disabled else "#9aa6ac")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(fill)
    painter.drawPolygon(QPolygonF([QPointF(21, 13), QPointF(21, 51), QPointF(50, 32)]))
    painter.end()
    return pixmap


def _rotate_pixmap(direction: str, disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#176b5b" if not disabled else "#76848a")
    painter.setPen(_pen(stroke.name(), 5))
    if direction == "left":
        painter.drawArc(QRectF(16, 15, 35, 35), 45 * 16, 270 * 16)
        painter.drawPolyline(QPolygonF([QPointF(17, 17), QPointF(16, 32), QPointF(30, 27)]))
    else:
        painter.drawArc(QRectF(13, 15, 35, 35), -135 * 16, 270 * 16)
        painter.drawPolyline(QPolygonF([QPointF(47, 17), QPointF(48, 32), QPointF(34, 27)]))
    painter.end()
    return pixmap


def _flip_pixmap(axis: str, disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#265a70" if not disabled else "#647177")
    fill = QColor("#d9f0ff" if not disabled else "#c4ccd0")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(fill)
    if axis == "horizontal":
        painter.drawPolygon(QPolygonF([QPointF(10, 17), QPointF(29, 32), QPointF(10, 47)]))
        painter.drawPolygon(QPolygonF([QPointF(54, 17), QPointF(35, 32), QPointF(54, 47)]))
        painter.drawLine(QPointF(32, 12), QPointF(32, 52))
    else:
        painter.drawPolygon(QPolygonF([QPointF(17, 10), QPointF(32, 29), QPointF(47, 10)]))
        painter.drawPolygon(QPolygonF([QPointF(17, 54), QPointF(32, 35), QPointF(47, 54)]))
        painter.drawLine(QPointF(12, 32), QPointF(52, 32))
    painter.end()
    return pixmap


def _settings_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#265a70" if not disabled else "#647177")
    accent = QColor("#f2b84b" if not disabled else "#9aa6ac")
    painter.setPen(_pen(stroke.name(), 4))
    for y, knob_x in [(19, 28), (32, 42), (45, 22)]:
        painter.drawLine(QPointF(13, y), QPointF(51, y))
        painter.setBrush(accent)
        painter.drawEllipse(QRectF(knob_x - 5, y - 5, 10, 10))
    painter.end()
    return pixmap


def _info_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#265a70" if not disabled else "#647177")
    fill = QColor("#d9f0ff" if not disabled else "#c4ccd0")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(fill)
    painter.drawEllipse(QRectF(14, 14, 36, 36))
    painter.drawLine(QPointF(32, 29), QPointF(32, 42))
    painter.drawPoint(QPointF(32, 23))
    painter.end()
    return pixmap


def _generic_pixmap(disabled: bool = False) -> QPixmap:
    pixmap, painter = _pixmap()
    stroke = QColor("#265a70" if not disabled else "#647177")
    fill = QColor("#d9f0ff" if not disabled else "#c4ccd0")
    painter.setPen(_pen(stroke.name(), 4))
    painter.setBrush(fill)
    painter.drawRoundedRect(QRectF(14, 14, 36, 36), 8, 8)
    painter.end()
    return pixmap


def modern_icon(icon_name: str | None) -> QIcon:
    if not icon_name:
        return QIcon()
    factory = _ICON_FACTORIES.get(icon_name, _generic_pixmap)
    icon = QIcon()
    icon.addPixmap(factory(False), QIcon.Mode.Normal, QIcon.State.Off)
    icon.addPixmap(factory(False), QIcon.Mode.Active, QIcon.State.Off)
    icon.addPixmap(factory(True), QIcon.Mode.Disabled, QIcon.State.Off)
    return icon


def modern_file_icon(info) -> QIcon:
    if info.isDir():
        return modern_icon("folder")
    suffix = info.suffix().lower()
    if suffix in {"bmp", "gif", "jpeg", "jpg", "png", "tif", "tiff", "webp"}:
        return modern_icon("image-x-generic")
    return modern_icon("text-x-generic")


class ModernFileIconProvider(QFileIconProvider):
    def icon(self, arg):  # noqa: N802 - Qt override name
        if hasattr(arg, "isDir"):
            return modern_file_icon(arg)
        return super().icon(arg)


_ICON_FACTORIES = {
    "folder": _folder_pixmap,
    "folder-open": _folder_pixmap,
    "folder-new": _folder_pixmap,
    "document-open": _folder_pixmap,
    "view-preview": _image_pixmap,
    "image-x-generic": _image_pixmap,
    "edit-cut": _scissors_pixmap,
    "edit-copy": _copy_pixmap,
    "edit-paste": _paste_pixmap,
    "edit-delete": _trash_pixmap,
    "document-print": _print_pixmap,
    "document-page-setup": _print_pixmap,
    "view-refresh": _refresh_pixmap,
    "go-previous": lambda disabled=False: _arrow_pixmap("left", disabled),
    "go-next": lambda disabled=False: _arrow_pixmap("right", disabled),
    "view-list-details": _browse_pixmap,
    "zoom-in": lambda disabled=False: _zoom_pixmap("in", disabled),
    "zoom-out": lambda disabled=False: _zoom_pixmap("out", disabled),
    "zoom-original": lambda disabled=False: _zoom_pixmap("original", disabled),
    "zoom-fit-best": lambda disabled=False: _zoom_pixmap("fit", disabled),
    "view-fullscreen": _fullscreen_pixmap,
    "media-playback-start": _play_pixmap,
    "object-rotate-left": lambda disabled=False: _rotate_pixmap("left", disabled),
    "object-rotate-right": lambda disabled=False: _rotate_pixmap("right", disabled),
    "object-flip-horizontal": lambda disabled=False: _flip_pixmap("horizontal", disabled),
    "object-flip-vertical": lambda disabled=False: _flip_pixmap("vertical", disabled),
    "preferences-system": _settings_pixmap,
    "help-about": _info_pixmap,
    "help-contents": _info_pixmap,
    "emblem-favorite": _folder_pixmap,
    "text-x-generic": _document_pixmap,
}
