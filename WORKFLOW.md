# WORKFLOW

This project is currently a local Python/PyQt6 prototype. Treat the local workstation as the source of truth for runtime behavior, screenshots, and launcher integration.

## Recommended Loop

1. Read the project notes.

```bash
cd /home/lbruce/Codex-Workspace/acdsee_port
sed -n '1,220p' README.md
sed -n '1,220p' AGENT_NOTES.md
```

2. Make the requested change in the smallest reasonable set of files.

3. Run syntax validation.

```bash
python3 -m py_compile acdsee_classic.py browser.py dialogs.py file_ops.py image_ops.py modern_icons.py settings.py viewer.py widgets.py
```

4. When the task affects visible behavior, run the app locally.

```bash
./run_acdsee_classic.sh
```

5. Report exactly what was changed and what was verified.

## Good Local CLI Tasks

- Implementing PyQt6 behavior.
- Running the app on the desktop.
- Checking local screenshots and image folders.
- Adjusting the runtime launcher or desktop shortcut.
- Verifying mouse, keyboard, menu, and toolbar behavior.

## Good Cloud Tasks

Cloud work is reasonable when the task can be done from project files alone:

- Documentation changes.
- Refactors that do not need GUI display.
- Small source edits that can be checked with `py_compile`.
- Tests or helper scripts that do not require desktop display.

Cloud sessions should not claim runtime GUI verification unless a desktop display is actually available.

## Files To Keep In Source

Keep:

- Python source files
- docs
- run scripts
- reference screenshots that guide design
- small representative screenshots such as `prototype_screenshot.png`

Do not normally keep:

- `__pycache__/`
- `.venv*/`
- local settings/cache data
- logs
- packaged build output
- temporary files

## Branching

If this project is split into its own repo or pushed to GitHub, use short branches for nontrivial work:

- `feature/<topic>`
- `fix/<topic>`
- `docs/<topic>`

Examples:

- `feature/view-mode-zoom-controls`
- `fix/details-sort-refresh`
- `docs/codex-project-handoff`

## Practical Rule

If the change touches behavior the user can see or feel, verify it locally when possible. If only static checks are possible, say that plainly.
