# Visual Workflow QA Skill

This folder contains a reusable Codex skill for browser-based visual QA and debugging. It helps Codex open a website or local app, follow a workflow, capture browser evidence, inspect DOM/CSS/console/network state, make small frontend fixes, and verify the same workflow again.

## What Is Included

- `SKILL.md`: the skill Codex reads when `$visual-workflow-qa` is invoked.
- `references/playwright-debugging.md`: Playwright debugging notes and examples.
- `scripts/create_playwright_workflow.py`: helper script for generating a Playwright test scaffold from JSON.
- `agents/openai.yaml`: UI metadata for the skill.

## Install Globally

This package has two use modes:

- Codex skill mode: use this folder.
- Portable agent mode: use the workspace-level `portable-agent-instructions.md` with Claude, Cursor, Windsurf, or another agent that has browser automation access.

## Use With Codex

Copy the skill folder into your Codex skills directory:

```bash
mkdir -p ~/.codex/skills
cp -R . ~/.codex/skills/visual-workflow-qa
```

If you use a custom `CODEX_HOME`, copy it there instead:

```bash
mkdir -p "$CODEX_HOME/skills"
cp -R . "$CODEX_HOME/skills/visual-workflow-qa"
```

## Use The Skill

Invoke it in Codex with:

```text
Use $visual-workflow-qa to test this workflow:
1. Open https://example.com
2. Go to About
3. Click Contact Us
4. Fill the form with fake test data
5. Submit only if it is safe to do so
6. Debug any visual or interaction issues you find
```

Good prompts include:

```text
Use $visual-workflow-qa on my local app. Start the dev server, open the home page, click Pricing, open Contact Sales, inspect the submit button styling, and fix anything inconsistent with the design system.
```

## Use With Claude, Cursor, Windsurf, Or Other Agents

This folder is packaged for Codex, but the workflow itself is agent-agnostic. For non-Codex agents, use the workspace-level `portable-agent-instructions.md` instead of the Codex skill wrapper.

Use it by attaching or pasting the portable instructions into the agent context, then prompt the agent with your workflow:

```text
Follow the attached Visual Workflow QA instructions. Open https://example.com, go to About, click Contact Us, fill the form with fake test data, inspect the submit button styling, capture desktop and mobile screenshots, and debug any visual or interaction issues.
```

The other agent still needs browser automation capability, such as Playwright, browser MCP, or an equivalent browser inspection tool. Without browser access, it can only reason from screenshots, code, and logs that you provide manually.

```text
Use $visual-workflow-qa to reproduce the mobile layout issue on /checkout. Capture screenshots at desktop and mobile sizes, check console/network errors, and tell me the smallest safe fix.
```

## What To Provide

For best results, include:

- The URL or local dev command.
- The workflow steps.
- Test credentials if login is required.
- Fake or approved test data for forms.
- Whether final submit actions are allowed.
- The expected visual behavior, if known.

## Project Site Guide

For repeated QA work, add a project-level onboarding guide instead of pasting long site context into every prompt. Use:

- `docs/visual-workflow-qa.md` for one project guide
- `docs/visual-workflow-qa/*.md` when one repo covers multiple sites

You can ask Codex to create the guide for a project. The guide should be based on a live browser exploration of the app, not only source inspection. Start with this prompt and replace the bracketed details with project-specific information:

```text
Can you please create a `docs/visual-workflow-qa.md` file for this project so I can use the visual QA workflow skill here in future sessions?

Important: please actually explore the live site before writing the guide. Do not stop at source inspection. Open the app in a real browser and test it like you would during a normal visual QA pass.

Project-specific details:
- QA URL or local dev command: [add the URL, local dev command, or environment startup steps]
- Main routes, pages, or components to sample: [add representative areas to inspect]
- Auth requirements and test credentials policy: [add login steps, credential location, or say no auth]
- Safe test data and mutation boundaries: [say whether forms, creates, updates, deletes, emails, uploads, purchases, or final submits are allowed]
- Known slow-loading areas or readiness signals: [add any loading indicators, page-ready signals, or timing notes]
- Browser/tooling notes: [add local networking, certificates, browser context, or automation constraints]

While exploring, pay attention to:
- How to know the page is loaded and ready.
- How to navigate to the target screens or states.
- How to use important controls, filters, forms, presets, or panels.
- How previews, generated output, live updates, or nested/interactive UI work.
- Any gotchas for browser automation, selectors, hidden inputs, fixed panels, local networking, auth, or browser tooling.

Explore a few representative workflows or components, not every screen one-by-one. Prefer examples that cover simple UI, form-related UI, and interactive or nested UI when the app has them.

If the in-app browser is unavailable, or the first URL check fails, do not assume the site is unavailable. Check whether it is a sandbox/networking issue and ask for approval to use a temporary browser QA fallback if needed. Keep any fallback tooling temporary and outside the project dependencies.

After exploring the live site, write `docs/visual-workflow-qa.md` with reusable project-level guidance for future QA sessions. Do not write only one-off instructions for today's task.

Preserve any existing `QA Details` section if present.
```

Suggested sections:

```md
# Visual Workflow QA

## Sites
- Local: http://example.local
- Staging: https://staging.example.com

## Roles And Test Data
- Admin: use provided test credentials only
- Customer: use fake checkout data; do not place real orders

## Site Walkthrough
- Dashboard: expected widgets, slow areas, readiness signals
- Store: product listing, cart, checkout boundaries

## Critical Workflows
- Login -> Dashboard
- Product -> Cart -> Checkout review

## Safety Boundaries
- Do not submit payments, send emails, or create production records unless approved
```

## Scaffold A Playwright Workflow

Create a workflow JSON file:

```json
{
  "title": "about contact workflow",
  "steps": [
    { "action": "goto", "url": "https://example.test" },
    { "action": "click", "role": "link", "name": "About" },
    { "action": "click", "role": "button", "name": "/contact us/i" },
    { "action": "fill", "label": "/name/i", "value": "Visual QA Test" },
    { "action": "fill", "label": "/email/i", "value": "visual.qa@example.test" },
    { "action": "screenshot", "name": "before-submit" },
    { "action": "inspect", "name": "submit-button", "locator": "page.getByRole('button', { name: /submit/i })" }
  ]
}
```

Generate a Playwright spec:

```bash
python3 scripts/create_playwright_workflow.py workflow.json tests/visual-workflow.spec.ts
```

Then run it in a project that already has Playwright installed:

```bash
npx playwright test tests/visual-workflow.spec.ts --trace on
```

## Safety Notes

Use staging or local environments when possible. For production websites, explicitly say whether Codex may submit forms, create records, send emails, upload files, or trigger payments. By default, the skill should use fake data and avoid destructive or externally visible actions unless permission is clear.
