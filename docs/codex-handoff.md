# Codex Handoff

Current goal: create a reusable Codex skill for browser-based visual workflow QA and debugging.

Constraints:
- Keep edits small and low-risk.
- Ask before major architectural or structural changes.
- Do not perform Git operations.
- Treat `GEMINI.md` as local rules if present.

Decisions:
- Created a standalone skill named `visual-workflow-qa` in this workspace so it can be shared or copied into global skills.
- Kept the core workflow in `SKILL.md`, with Playwright-specific recipes in a reference file.
- Added a small Python helper to scaffold Playwright workflow specs from JSON.
- Added portable instructions for non-Codex agents such as Claude, Cursor, or Windsurf.
- Symlinked `~/.codex/skills/visual-workflow-qa` to this repo's `visual-workflow-qa` folder for live iteration.
- Added explicit safety defaults for fresh logged-out browser contexts and workspace-local tooling only.
- Added a blocked tooling path so agents ask for Playwright/local tooling approval instead of hand-rolling CDP/WebSocket browser automation.
- Tightened execution discipline after test runs showed repeated temporary script patching: hard preflight, milestone logs, one diagnostic retry, and exact locator mismatch reporting.
- Added video recording guidance for QA walkthrough evidence; generated Playwright specs now retain video on failure by default.
- Moved the visual workflow QA README into `visual-workflow-qa/README.md` after the workspace became a multi-skill folder.
- Updated `~/.codex/skills/visual-workflow-qa` symlink to point at `/Users/souptikdatta/Documents/codex-skills/visual-workflow-qa`.
- Added root `AGENTS.md` with a focused `Coding Workflow` section requiring `visual-workflow-qa` verification only for browser-facing coding changes.
- Made human-readable video the default whenever video recording is enabled; fast Playwright-style video is now opt-in via explicit user request or `fastVideo`.
- Removed default QA video overlays after review; prefer actual screen recording when available, or clean Playwright page video plus separate console/network artifacts.
- Added a no-silent-fallback rule: when screen recording is requested but unavailable, agents must label any fallback as Playwright page video and disclose the limitation.
- Added a global `AGENTS.md` Figma workflow rule: use Figma MCP as source of truth for Figma design/code tasks, then verify browser-facing work with `visual-workflow-qa`.
- Added patient local/plugin-heavy app readiness guidance: avoid `networkidle` alone, wait up to 45-60 seconds for app-specific signals, and report waited signals/time if blocked.
- Added project site guide convention: read `docs/visual-workflow-qa.md` or relevant `docs/visual-workflow-qa/*.md` as QA onboarding before browser testing.
- Added a generalized README prompt users can give Codex to create `docs/visual-workflow-qa.md` after live browser exploration, with placeholders for project-specific QA details.

Files touched:
- `AGENTS.md`
- `README.md`
- `portable-agent-instructions.md`
- `visual-workflow-qa/README.md`
- `visual-workflow-qa/SKILL.md`
- `visual-workflow-qa/agents/openai.yaml`
- `visual-workflow-qa/references/playwright-debugging.md`
- `visual-workflow-qa/scripts/create_playwright_workflow.py`
- `docs/codex-handoff.md`

Open issues:
- The official `quick_validate.py` could not run because this Python environment lacks PyYAML.
- The skill has not been forward-tested on a real website workflow yet.

Next steps:
- Install PyYAML or run validation in an environment that has it, then run `quick_validate.py`.
- Optionally run the scaffold helper against a sample workflow.
