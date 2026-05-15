import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PIL import Image
from PyQt6.QtWidgets import QApplication

import image_ops
from acdsee_classic import MainWindow
from settings import AppStore
from viewer import ViewerWindow


class GifAnimationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def make_gif(self, folder: Path, name: str, frames: int) -> Path:
        path = folder / name
        images = []
        for index in range(frames):
            image = Image.new("RGBA", (12, 10), (index * 80, 20, 160, 255))
            images.append(image)
        images[0].save(path, save_all=True, append_images=images[1:], duration=80, loop=0)
        return path

    def make_store(self, folder: Path) -> AppStore:
        os.environ["XDG_CONFIG_HOME"] = str(folder / "config")
        return AppStore()

    def test_animated_gif_detector_distinguishes_single_and_multi_frame_gifs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            animated = self.make_gif(folder, "animated.gif", 2)
            still = self.make_gif(folder, "still.gif", 1)

            detector = getattr(image_ops, "is_animated_gif", None)

            self.assertIsNotNone(detector)
            self.assertTrue(detector(animated))
            self.assertFalse(detector(still))

    def test_viewer_uses_movie_for_animated_gif_when_enabled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            gif = self.make_gif(folder, "animated.gif", 2)
            store = self.make_store(folder)
            store.settings.display_disable_gif_animation = False

            viewer = ViewerWindow(store, [gif], gif)
            try:
                self.assertIsNotNone(getattr(viewer, "gif_movie", None))
                self.assertEqual(viewer.image_label.movie(), viewer.gif_movie)
            finally:
                viewer.close()

    def test_viewer_keeps_static_pixmap_when_gif_animation_is_disabled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            gif = self.make_gif(folder, "animated.gif", 2)
            store = self.make_store(folder)
            store.settings.display_disable_gif_animation = True

            viewer = ViewerWindow(store, [gif], gif)
            try:
                self.assertIsNone(getattr(viewer, "gif_movie", None))
                self.assertIsNone(viewer.image_label.movie())
            finally:
                viewer.close()

    def test_same_window_view_mode_uses_movie_for_animated_gif_when_enabled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            gif = self.make_gif(folder, "animated.gif", 2)
            os.environ["XDG_CONFIG_HOME"] = str(folder / "config")

            window = MainWindow()
            try:
                window.store.settings.display_disable_gif_animation = False
                window.image_files = [gif]
                window.image_index = 0
                window.load_view_image()

                self.assertIsNotNone(window.gif_movie)
                self.assertEqual(window.view_label.movie(), window.gif_movie)
            finally:
                window.close()

    def test_gif_playback_does_not_start_same_window_slideshow(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            gif = self.make_gif(folder, "animated.gif", 2)
            os.environ["XDG_CONFIG_HOME"] = str(folder / "config")

            window = MainWindow()
            try:
                window.store.settings.display_disable_gif_animation = False
                window.image_files = [gif]
                window.image_index = 0
                window.load_view_image()

                self.assertIsNotNone(window.gif_movie)
                self.assertFalse(window.slide_timer.isActive())
                self.assertEqual(window.image_index, 0)
            finally:
                window.close()

    def test_preview_uses_movie_for_selected_animated_gif_when_enabled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            gif = self.make_gif(folder, "animated.gif", 2)
            os.environ["XDG_CONFIG_HOME"] = str(folder / "config")

            window = MainWindow()
            try:
                window.store.settings.display_disable_gif_animation = False
                window.start_preview_gif_movie(gif)

                self.assertIsNotNone(window.preview_gif_movie)
                self.assertEqual(window.preview.movie(), window.preview_gif_movie)
                self.assertFalse(window.slide_timer.isActive())
            finally:
                window.close()


if __name__ == "__main__":
    unittest.main()
