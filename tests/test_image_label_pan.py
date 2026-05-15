import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import QPoint
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QApplication

from widgets import ImageLabel


class ImageLabelPanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def test_large_pixmap_can_pan_without_exposing_empty_edges(self) -> None:
        label = ImageLabel()
        label.setMinimumSize(0, 0)
        label.resize(200, 120)
        label.setPixmap(QPixmap(400, 240))

        self.assertTrue(label.can_pan())

        label.pan_by(QPoint(500, 500))
        rect = label.pixmap_rect()

        self.assertEqual(rect.left(), 0)
        self.assertEqual(rect.top(), 0)

        label.pan_by(QPoint(-1000, -1000))
        rect = label.pixmap_rect()

        self.assertEqual(rect.right(), label.width() - 1)
        self.assertEqual(rect.bottom(), label.height() - 1)

    def test_small_pixmap_stays_centered(self) -> None:
        label = ImageLabel()
        label.setMinimumSize(0, 0)
        label.resize(200, 120)
        label.setPixmap(QPixmap(80, 40))

        self.assertFalse(label.can_pan())

        label.pan_by(QPoint(50, 50))
        rect = label.pixmap_rect()

        self.assertEqual(rect.left(), 60)
        self.assertEqual(rect.top(), 40)


if __name__ == "__main__":
    unittest.main()
