import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import QByteArray, QMimeData, QUrl
from PyQt6.QtWidgets import QApplication

from acdsee_classic import MainWindow


class FileClipboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def make_window(self, folder: Path) -> MainWindow:
        os.environ["XDG_CONFIG_HOME"] = str(folder / "config")
        return MainWindow()

    def test_copy_places_selected_files_on_desktop_clipboard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            first = folder / "first.jpg"
            second = folder / "second.jpg"
            first.write_text("first", encoding="utf-8")
            second.write_text("second", encoding="utf-8")

            window = self.make_window(folder)
            try:
                window.set_file_clipboard([first, second], cut=False)
                mime = QApplication.clipboard().mimeData()

                self.assertTrue(mime.hasUrls())
                self.assertEqual([url.toLocalFile() for url in mime.urls()], [str(first), str(second)])
                self.assertEqual(bytes(mime.data("application/x-kde-cutselection")), b"0")
                paths, cut = window.file_clipboard_contents()
                self.assertEqual(paths, [first, second])
                self.assertFalse(cut)
            finally:
                window.close()
                QApplication.clipboard().clear()

    def test_cut_marker_round_trips_for_kde_clipboard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            file_path = folder / "move-me.png"
            file_path.write_text("move", encoding="utf-8")

            window = self.make_window(folder)
            try:
                window.set_file_clipboard([file_path], cut=True)

                paths, cut = window.file_clipboard_contents()

                self.assertEqual(paths, [file_path])
                self.assertTrue(cut)
            finally:
                window.close()
                QApplication.clipboard().clear()

    def test_gnome_file_clipboard_payload_can_be_pasted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            file_path = folder / "external.jpg"
            file_path.write_text("external", encoding="utf-8")
            mime = QMimeData()
            uri = QUrl.fromLocalFile(str(file_path)).toString()
            mime.setData("x-special/gnome-copied-files", QByteArray(f"copy\n{uri}".encode("utf-8")))
            QApplication.clipboard().setMimeData(mime)

            window = self.make_window(folder)
            try:
                paths, cut = window.file_clipboard_contents()

                self.assertEqual(paths, [file_path])
                self.assertFalse(cut)
            finally:
                window.close()
                QApplication.clipboard().clear()

    def test_copying_file_into_same_folder_gets_copy_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            file_path = folder / "photo.jpg"
            file_path.write_text("photo", encoding="utf-8")

            window = self.make_window(folder)
            try:
                target = window.resolve_duplicate_target(file_path, file_path, move=False)

                self.assertIsNotNone(target)
                self.assertNotEqual(target, file_path)
                self.assertEqual(target.parent, folder)
            finally:
                window.close()

    def test_paste_copy_into_same_folder_creates_duplicate_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            file_path = folder / "photo.jpg"
            file_path.write_text("photo", encoding="utf-8")

            window = self.make_window(folder)
            try:
                window.current_dir = folder
                window.set_file_clipboard([file_path], cut=False)
                window.paste_files()

                copies = sorted(path for path in folder.iterdir() if path.is_file() and path.name != "photo.jpg")
                self.assertEqual(len(copies), 1)
                self.assertEqual(copies[0].read_text(encoding="utf-8"), "photo")
            finally:
                window.close()
                QApplication.clipboard().clear()


if __name__ == "__main__":
    unittest.main()
