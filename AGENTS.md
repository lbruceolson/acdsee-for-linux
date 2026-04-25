# AGENTS.md

Instructions for Codex sessions working in this project.

## Project Scope

This directory contains the ACDSee Classic Linux Port Prototype, a PyQt6 image browser/viewer that recreates the old ACDSee32/ACDSee Classic workflow on Linux.

Primary path:

```text
/home/lbruce/Codex-Workspace/acdsee_port
```

## Standing Safety Rule

Never perform operations that may risk the integrity of the datasets in the RAIDZ on the Proxmox server at `10.0.0.50` without explicit permission.

This ACDSee project should not need Proxmox, storage, or homelab access for normal work.

## Working Style

- Make runnable changes when the user asks for implementation.
- Keep behavior close to the classic ACDSee references in `reference_screens/`.
- Use the supplied screenshots as the source of truth for palette and UI fidelity.
- Prefer explicit interaction behavior over abstract design discussion.
- Keep changes scoped to this project unless the user asks for workstation or launcher work.
- Preserve the current Python/PyQt6 prototype structure unless a refactor clearly improves maintainability.

## Important Files

- `README.md`: user-facing overview and run instructions
- `AGENT_NOTES.md`: fast handoff for future Codex sessions
- `WORKFLOW.md`: local and cloud workflow guidance
- `PROMPTS.md`: reusable prompts for Codex CLI and Codex Cloud
- `acdsee_classic.py`: main browser window and same-window View Mode workflow
- `settings.py`: settings store, constants, shortcuts, and color schemes
- `modern_icons.py`: high-contrast branch-owned icons for folders, file rows, and toolbar actions
- `dialogs.py`: Options, Describe, Batch Rename, and Convert dialogs
- `widgets.py`: reusable Qt widgets
- `viewer.py`: standalone viewer window
- `image_ops.py`: image detection, metadata, conversion, rotate, and flip helpers
- `file_ops.py`: filesystem copy, move, delete, and destination helpers
- `browser.py`: browser file-list filtering and sorting helpers
- `run_acdsee_classic.sh`: local runtime launcher
- `reference_screens/`: screenshots used for visual and behavior reference

## Validation

For syntax checks:

```bash
cd /home/lbruce/Codex-Workspace/acdsee_port
python3 -m py_compile acdsee_classic.py browser.py dialogs.py file_ops.py image_ops.py modern_icons.py settings.py viewer.py widgets.py
```

For a local runtime check:

```bash
cd /home/lbruce/Codex-Workspace/acdsee_port
./run_acdsee_classic.sh
```

GUI verification may require the user's desktop session. If a sandboxed session cannot display the app, report the limitation and still run static checks.

## Known Session Context

Prior development session:

```bash
codex resume 019dab9f-7660-7883-a258-26e8fd80cee4 -C /home/lbruce
```

The nearest git root has historically been `/home/lbruce/Codex-Workspace`, and this folder may appear as an untracked project directory from that root.
