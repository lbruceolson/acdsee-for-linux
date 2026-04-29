# ACDSee Classic Linux Port Prototype

This is a PyQt6 prototype of the old ACDSee32/ACDSee Classic workflow based on the supplied screenshots and help captures.

The `lbruceolson/modern-design-v1` branch is a modernized UI direction with a separate app identity and settings profile. The preserved classic version remains available on the `classic-baseline` branch.

## Run

```bash
cd /home/lbruce/Codex-Workspace/acdsee_port
python3 acdsee_classic.py
```

Runtime dependencies already present in this workspace:

- Python 3
- PyQt6
- Pillow

## Modern Design Branch

This branch introduces:

- `ACDSee Modern` window/application identity.
- A separate config profile at `acdsee-modern-v1`, so modern settings do not overwrite the classic prototype settings.
- `Modern Studio` as the default appearance, plus `Modern Graphite` as a darker photo-workspace option.
- Cleaner toolbar spacing, panel borders, hover/selection states, alternating rows, and modern preview/viewer surfaces.

## Codex Project Files

Future Codex sessions should start with:

- `AGENTS.md` for standing instructions and validation commands.
- `AGENT_NOTES.md` for current project context and handoff notes.
- `WORKFLOW.md` for the local/cloud working loop.
- `PROMPTS.md` for reusable Codex CLI and Codex Cloud prompts.
- `VERSIONING.md` for the local branch/version strategy.

## Implemented

- Classic browser window with menu bar, toolbar, folder tree, path field, details list, preview pane, and status bar.
- Parent-folder `..` entry at the top of the browser list for tree navigation without opening the folder panel.
- Image metadata columns: size, dimensions, bit depth approximation, format, and user description.
- Folder browsing, refresh, show hidden files, favorites, new folder, rename, delete, copy, cut, paste, copy-to, move-to.
- Real Browse Mode thumbnail/icon views for `Thumbnails`, `Big Icons`, and `Small Icons`, alongside `List` and `Details` table views.
- Details/List column headers are interactive: columns can be resized manually, clicked to sort, and the sort column/order is preserved across refreshes.
- Mouse wheel scrolling through the browser file list.
- Browse Mode right-click context menu for common file actions, plus favorite-folder removal from the favorites pane.
- Same-window View Mode entered by double-clicking an image or using View > View Mode. The image fills the main window, viewer commands are available through keyboard shortcuts, the toolbar, and a right-click context menu, and Esc or double-clicking the image pane returns to Browse Mode.
- View Mode mouse wheel navigation through current-directory images, wrapping from bottom to top; Home/End jump to first/last image.
- View Mode rectangular mouse selection: drag on the image, release to keep the selection, then click inside it to zoom into that region; click outside or run another viewer operation to clear it.
- Batch conversion to JPEG, PNG, BMP, GIF, TIFF, and WEBP.
- Batch rename using a numbered pattern.
- JPEG rotate/flip operations.
- File listing generation.
- Tabbed Options dialog matching the original Browser, File List, Thumbnails, Viewer, Slide Show, Display, Filing, and Miscellaneous categories.
- Display > Appearance color scheme selector with Classic, Windows 95, Windows Modern, Light, Dark, Slate, and High Contrast schemes.
- Viewer > Window position options are functional: auto-size to image, center after auto-sizing, snap cursor to the mode-change toolbar button, and persist View Mode geometry.
- View > Controls submenu for showing or hiding the toolbar, status bar, path box, folder tree, favorites pane, and preview area.
- File-list display settings like grid lines, full-row select, column auto-width, and KB-size display now affect the live browser UI.
- Copy/move destination collisions respect the duplicate-file behavior setting, including auto-rename and overwrite paths.
- Linux-friendly Shell/Open With behavior.

## Known Gaps

- Windows shell integrations, drive labels, special Windows folders, registry preferences, and WinHelp integration are translated to Linux filesystem paths and local JSON settings.
- Wallpaper/desktop-setting style functions from the original ACDSee help are not implemented. On KDE Plasma this should be a separate, explicit integration using Plasma scripting or portal APIs.
- Lossless JPEG rotation is not guaranteed. Pillow rewrites files; a later native version should use `jpegtran`/libjpeg lossless transforms where possible.
- Some original ACDSee formats may not load unless Qt/Pillow support them. Common Linux image formats are supported.
- The original public-domain binary's exact icon art and proprietary help text were not embedded; the UI recreates behavior from the screenshots.

## Code Organization

- `acdsee_classic.py` contains the main browser window and same-window View Mode workflow.
- `settings.py` contains persisted settings, app constants, keyboard shortcut helpers, and color schemes.
- `modern_icons.py` contains the modern branch's high-contrast icon drawing helpers.
- `dialogs.py` contains Options, Describe, Batch Rename, and Convert dialogs.
- `widgets.py` contains reusable Qt widgets such as the image label and file-list table.
- `viewer.py` contains the standalone image viewer window used by print/viewer-adjacent flows.
- `image_ops.py` contains image detection, metadata text, conversion, rotate, and flip helpers.
- `file_ops.py` contains copy, move, and delete filesystem helpers.
- `browser.py` contains browser file-list filtering and sorting helpers.

## Native Port Path

The clean native target is Qt 6/C++ for KDE/CachyOS. This prototype maps directly to:

- `QMainWindow` browser and viewer windows
- `QFileSystemModel`/custom file table model
- `QImageReader`/`QImageWriter` for format support
- `KIO` or Qt desktop services for open-with behavior
- JSON settings via `QStandardPaths::AppConfigLocation`
