# VERSIONING

This project is maintained as a local git repo so UI directions can diverge without losing older runnable versions.

## Branches

- `main`: classic baseline and stable integration branch.
- `classic-baseline`: pointer to the preserved classic version before modern UI experiments.
- `lbruceolson/modern-design-v1`: first modernized PyQt6 design branch.

Current modern branch identity:

- App name: `ACDSee Modern`
- Config profile: `acdsee-modern-v1`
- Default theme: `Modern Studio`
- Alternate modern theme: `Modern Graphite`

## Returning To An Older Version

To return to the classic baseline:

```bash
cd /home/lbruce/Codex-Workspace/acdsee_port
git switch classic-baseline
python3 -m py_compile acdsee_classic.py browser.py dialogs.py file_ops.py image_ops.py settings.py viewer.py widgets.py
./run_acdsee_classic.sh
```

To return to the modern design branch:

```bash
cd /home/lbruce/Codex-Workspace/acdsee_port
git switch lbruceolson/modern-design-v1
python3 -m py_compile acdsee_classic.py browser.py dialogs.py file_ops.py image_ops.py settings.py viewer.py widgets.py
./run_acdsee_classic.sh
```

## New Design Experiments

Use a new branch for each substantial UI direction:

```bash
git switch main
git switch -c lbruceolson/<design-branch-name>
```

Keep each branch runnable. After edits, run the `py_compile` check before handing the app back.
