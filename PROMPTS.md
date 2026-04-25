# PROMPTS

Reusable prompts for working on the ACDSee Classic Linux Port Prototype.

## Codex CLI

Use this for local implementation and verification:

```text
Project: /home/lbruce/Codex-Workspace/acdsee_port
Read README.md, AGENTS.md, AGENT_NOTES.md, and WORKFLOW.md first.
Make the requested change, run the py_compile validation command, and launch the app locally if the change affects visible GUI behavior.
Task: <describe the change>
```

## Codex CLI In Cowork Mode

Use this when you want execution-first behavior:

```text
Project: /home/lbruce/Codex-Workspace/acdsee_port
Cowork Mode on.
Read README.md, AGENTS.md, AGENT_NOTES.md, and WORKFLOW.md first.
Use the reference screenshots as the source of truth for classic UI styling.
Implement the task, verify it locally where possible, and report residual risks.
Task: <describe the change>
```

## Resume Prior ACDSee Development Session

Use this when you want to reopen the known prior local development session:

```bash
codex resume 019dab9f-7660-7883-a258-26e8fd80cee4 -C /home/lbruce
```

## Codex Cloud

Use this if the project is available in a GitHub repo and the task is repo-only:

```text
Repo: <repo-name>
Read README.md, AGENTS.md, AGENT_NOTES.md, WORKFLOW.md, and PROMPTS.md first.
Work only from committed project files.
Do not assume access to my workstation, local display, desktop launcher, image folders, LAN systems, SSH keys, or prior CLI session context.
Run static checks if available and describe any local GUI verification still needed.
Task: <describe the change>
```

## Local GUI Verification

Use this after source changes when the behavior needs desktop confirmation:

```text
Project: /home/lbruce/Codex-Workspace/acdsee_port
Run the app with ./run_acdsee_classic.sh and verify the affected Browse Mode or View Mode behavior.
If the GUI cannot be launched from the current session, run py_compile and report the display limitation clearly.
Focus area: <describe the UI flow>
```

## Documentation Pass

Use this when updating handoff docs:

```text
Project: /home/lbruce/Codex-Workspace/acdsee_port
Update the repo-local docs so future Codex sessions can understand the current architecture, run loop, validation command, and known local limitations.
Keep the instructions practical and specific to this PyQt6 ACDSee-style prototype.
```
