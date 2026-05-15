import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication

from acdsee_classic import MainWindow
from settings import Settings


class StartupDirectoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def test_startup_uses_saved_directory_when_recent_folder_setting_is_enabled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            recent = Path(tmp) / "recent"
            recent.mkdir()
            settings = Settings(startup_path=str(recent), start_most_recent_folder=True)

            self.assertEqual(MainWindow.startup_directory(settings), recent.resolve())

    def test_startup_uses_home_when_recent_folder_setting_is_disabled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            recent = Path(tmp) / "recent"
            recent.mkdir()
            settings = Settings(startup_path=str(recent), start_most_recent_folder=False)

            self.assertEqual(MainWindow.startup_directory(settings), Path.home())

    def test_successful_navigation_remembers_directory_for_next_launch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            os.environ["XDG_CONFIG_HOME"] = str(folder / "config")
            recent = folder / "recent"
            recent.mkdir()

            window = MainWindow()
            try:
                window.change_dir(recent)

                self.assertEqual(window.store.settings.startup_path, str(recent.resolve()))
            finally:
                window.close()


if __name__ == "__main__":
    unittest.main()
