# AGENT_NOTES

Fast handoff for Codex sessions working on the ACDSee Classic Linux Port Prototype.

## What This Project Is

`acdsee_port` is a Python/PyQt6 prototype of a classic ACDSee-style image browser and viewer for Linux. It is currently a local workstation project, not a packaged application.

This branch, `lbruceolson/modern-design-v1`, is the first modernized design version. The classic prototype has been preserved on the `classic-baseline` branch.

The goal is to recreate the old ACDSee Classic workflow with practical Linux behavior:

- Browse folders and image files quickly.
- Show image metadata and previews.
- Open images in a same-window View Mode.
- Preserve classic keyboard, mouse, toolbar, and menu behavior where it makes sense.
- Use screenshots in `reference_screens/` for visual fidelity.

## Current Baseline

The app already includes:

- Browse Mode with folder tree, details list, path field, preview pane, toolbar, menu bar, and status bar.
- Parent-folder `..` row for navigation.
- Thumbnail, icon, list, and details views.
- Sortable and resizable details columns.
- File operations: rename, delete, copy, cut, paste, copy-to, move-to, and new folder.
- Favorites pane.
- Same-window View Mode with wheel navigation, Home/End, Esc return, and double-click return.
- Batch conversion and batch rename dialogs.
- Options dialog with multiple classic categories.
- Appearance themes, including classic and Windows-like schemes.
- Linux-friendly shell/open-with behavior.

Modern branch additions:

- App/window identity is `ACDSee Modern`.
- Default appearance is `Modern Studio`.
- Alternate dark appearance is `Modern Graphite`.
- Settings are stored under the `acdsee-modern-v1` config profile to keep this branch separate from the classic version.
- Folder tree, file list, thumbnail, and toolbar icons are drawn by `modern_icons.py` for stronger contrast across light and dark backgrounds.

## Project Layout

- `acdsee_classic.py`: main `QMainWindow`, Browse Mode, View Mode, menus, toolbar, and orchestration.
- `settings.py`: `AppStore`, persisted settings, app constants, shortcuts, and color scheme stylesheets.
- `modern_icons.py`: branch-owned high-contrast icons used instead of low-contrast system theme icons.
- `dialogs.py`: Options, Describe, Batch Rename, and Convert dialogs.
- `widgets.py`: `FileListTable`, `ImageLabel`, `ThumbnailList`, and reusable widget behavior.
- `viewer.py`: standalone viewer window for viewer-adjacent flows.
- `image_ops.py`: image type checks, properties, conversion, rotate, flip, and display helpers.
- `file_ops.py`: copy/move/delete helpers and duplicate destination handling.
- `browser.py`: file-list filtering and sorting helpers.
- `run_acdsee_classic.sh`: runtime launcher.
- `reference_screens/`: screenshots from classic ACDSee and related UI references.

## Important Interaction Notes

- The user prefers concrete runnable behavior changes.
- Use the screenshots as visual source of truth when tuning palettes or classic UI styling.
- View Mode keyboard and mouse behavior is centered around the image label event handling.
- Browser list wheel behavior belongs in the custom `FileListTable`.
- Keep the parent-folder row behavior intact unless the user explicitly changes it.

## Local Run

```bash
cd /home/lbruce/Codex-Workspace/acdsee_port
./run_acdsee_classic.sh
```

Equivalent direct command:

```bash
python3 acdsee_classic.py
```

## Validation

Use syntax checks after code edits:

```bash
cd /home/lbruce/Codex-Workspace/acdsee_port
python3 -m py_compile acdsee_classic.py browser.py dialogs.py file_ops.py image_ops.py modern_icons.py settings.py viewer.py widgets.py
```

If display access is available, also launch the app and verify the changed flow in the UI.

## Codex Session Context

Known prior development session:

```bash
codex resume 019dab9f-7660-7883-a258-26e8fd80cee4 -C /home/lbruce
```

Project path:

```text
/home/lbruce/Codex-Workspace/acdsee_port
```

Runtime launcher:

```text
/home/lbruce/Codex-Workspace/acdsee_port/run_acdsee_classic.sh
```

Desktop shortcut observed in prior work:

```text
/home/lbruce/Desktop/ACDSee Classic.desktop
```

## Cloud Limitations

Codex Cloud should assume it can work from committed repo/project files only.

Cloud sessions should not assume access to:

- the local desktop display
- local launcher files outside this directory
- user image folders outside the repo
- prior CLI session files
- LAN or homelab systems
- `/home/lbruce` paths outside the checked-out project

Use local Codex CLI for GUI runtime checks, desktop launcher work, workstation paths, and anything involving local files outside the project.
