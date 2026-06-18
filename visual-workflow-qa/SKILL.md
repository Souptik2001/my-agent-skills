---
name: visual-workflow-qa
description: Browser-driven visual QA and debugging for websites or web apps. Use when Codex is asked to open a URL or local app, follow a user workflow, inspect visual/UI defects, reproduce browser behavior, capture screenshots, check console/network errors, inspect DOM or CSS, compare desktop/mobile states, create or run Playwright-style tests, and then make or recommend frontend fixes based on browser evidence. Before browser automation, require a complete project QA guide (`docs/visual-workflow-qa.md` or `docs/visual-workflow-qa/*.md`) or complete user-provided QA details; if the guide is missing, empty, or incomplete, ask for the missing details and offer to create/update the guide before starting QA.
---

# Visual Workflow QA

## Overview

Use a real browser to reproduce the workflow, gather evidence, debug from the page outward, and verify the fix with the same workflow. Prefer Playwright when available because it can capture screenshots, traces, console logs, network failures, DOM state, computed styles, and viewport-specific behavior.

## Mandatory QA Context Gate

Before launching or controlling any browser, establish the QA target and workflow from a complete project guide or from explicit user-provided details. If `docs/visual-workflow-qa.md` / `docs/visual-workflow-qa/*.md` is missing, empty, or incomplete for the requested workflow, stop and ask for the missing details. Offer to create or update `docs/visual-workflow-qa.md` before proceeding.

Do not start browser automation merely because a URL, screenshot, current browser tab, package name, or local app appears plausible. Do not invent target URLs, credentials, login steps, destructive-action permissions, readiness signals, or workflow steps.

Proceed without creating/updating the guide only if the user explicitly says to proceed without it and provides enough details to run the workflow safely.

## Safety Defaults

- Always start browser testing in a fresh, temporary, logged-out browser context unless the user explicitly provides login steps, test credentials, or approved saved auth state.
- Do not reuse a user's personal browser profile, cookies, localStorage, or existing logged-in session.
- Keep QA tooling out of the user's project by default. Do not modify the project's `package.json`, lockfiles, dependency manifests, or committed test config just to run browser QA unless the user explicitly asks for that.
- Prefer existing browser tooling first. If fallback tooling is needed, ask to use a disposable sandbox such as `/tmp/visual-workflow-qa-*` with `npx`, local package cache, and a temporary browser path. Make clear that this may download npm packages and/or browsers, will not touch project dependency files, and should be removed after QA unless artifacts need to be kept.
- Do not install Playwright, browsers, npm packages, or other tooling globally unless the user explicitly approves it.
- If a missing tool prevents testing, ask for a sandboxed fallback instead of silently accepting source-only verification, unless the user has already said not to install/download/run browser tooling.
- Use supported browser automation only. Do not hand-roll Chrome DevTools Protocol, WebSocket clients, browser profile scripts, or similar fragile automation to avoid asking for a proper local tool.

## Project Site Guide

Before browser testing, look in the target project for a QA onboarding guide:

- Default: `docs/visual-workflow-qa.md`
- Multi-site projects: `docs/visual-workflow-qa/*.md`

Use these files as the site walkthrough before testing. Read only the relevant site or workflow sections. Good content includes domains/local URLs, roles and credentials policy, important routes, expected page states, dashboard/workspace concepts, known slow-loading areas, readiness signals, risky actions to avoid, and critical workflows.

If the guide is missing, empty, or lacks the information needed to run the requested QA safely and reproducibly, stop before browser automation. Ask the user for the missing details, and offer to create or update `docs/visual-workflow-qa.md` with those details for future runs. Useful questions include the target URL, auth/login requirements, test credentials location or policy, exact workflow to verify, allowed data mutations, readiness signals, and any routes or accounts to avoid.

## Workflow

1. Establish boundaries before interacting with external or production systems:
   - Confirm whether submissions, purchases, uploads, emails, account creation, destructive actions, or data mutations are allowed.
   - Use fake or test data by default.
   - Prefer staging/local URLs when available.
   - Respect repository instructions before installing tools or changing code.

2. Run a hard preflight before browser attempts:
   - Read local project instructions first.
   - Read any relevant project site guide (`docs/visual-workflow-qa.md` or `docs/visual-workflow-qa/*.md`) before browser testing.
   - If the site guide is missing, empty, or incomplete for the requested workflow, ask for the missing QA details and offer to create/update `docs/visual-workflow-qa.md`. Do not invent URLs, credentials, destructive-action permissions, or workflow steps.
   - Identify the dev command, package manager, framework, and any existing Playwright/Cypress/testing setup.
   - Confirm a supported browser automation tool is available before creating scripts, launching browsers, or attempting the workflow.
   - If the preferred browser surface is unavailable, do not merely run build/source checks and move on. Ask for approval to use a disposable sandboxed fallback, unless the user explicitly prohibited downloads/installs/browser QA.
   - When asking, name the blocked tool, the proposed temporary directory, whether packages/browsers may be downloaded, and that project `package.json`/lockfiles will not be modified.

3. Reproduce the requested workflow:
   - Visit the provided URL or start the local app.
   - Follow the steps exactly as described.
   - Capture screenshots before and after meaningful interactions.
   - Exercise the workflow at the requested viewport sizes, or at minimum desktop and mobile for visual issues.
   - Log major milestones from the first run so hangs and failures are diagnosable.
   - Do not treat `networkidle` alone as proof that a local app is ready.
   - For local URLs (`localhost`, `127.0.0.1`, `*.local`) or plugin-heavy WordPress/WooCommerce apps, allow up to 45-60 seconds after login, route changes, or dashboard navigation for app-specific readiness signals.
   - Prefer readiness signals over blind sleeps: target control visible, skeleton/loading placeholders gone, dashboard/workspace populated, or expected route/view title present.

4. Collect browser evidence:
   - Console errors and warnings.
   - Failed or suspicious network requests.
   - Screenshots and, when useful, Playwright traces/videos.
   - When the user asks for video or screen recording, first determine whether actual screen recording with a headed browser is available. Do not silently substitute Playwright page video for actual screen recording: if actual screen recording is unavailable, explicitly say so before or in the final report and label the artifact as Playwright page video. If using Playwright page video, make it human-readable by default: slow interactions slightly and pause briefly after page loads/actions/final states. Do not inject visual overlays into the tested page unless the user explicitly asks for that. For console/network checks, provide separate evidence artifacts such as the final report, JSON attachment, trace, or HTML report. Fast Playwright-style recordings should be used only when the user explicitly asks for speed or machine-oriented traces.
   - DOM snippets for the affected elements.
   - Computed styles and layout boxes for the affected elements.
   - Focus, hover, disabled, loading, validation, and submitted states when relevant.

5. Diagnose with the smallest useful scope:
   - Compare the broken element with nearby or canonical components.
   - Check design tokens, CSS specificity, inherited styles, media queries, pseudo-states, stacking context, overflow, and responsive constraints.
   - Avoid broad refactors unless the user approves them.

6. Fix and verify:
   - Patch the smallest set of files that explains the observed issue.
   - Rerun the same browser workflow.
   - Include the verification command and the evidence captured.
   - If the issue cannot be fixed locally, report the blocker and preserve useful reproduction details.
   - Use at most one diagnostic retry for ambiguous browser failures. The initial attempt may include longer local-site readiness waits; after one diagnostic retry, stop and report the evidence instead of repeatedly editing temporary scripts.

## Blocked Tooling Path

If browser automation is unavailable and installing or downloading fallback tooling requires approval, stop before launching ad hoc browser automation. Ask for approval to use a disposable sandbox whenever browser evidence materially matters. Report:

1. The workflow that could not be completed.
2. The missing supported tool.
3. The exact temporary/sandboxed command or command shape you want approval to run.
4. Whether the command may download packages or browsers.
5. That the project dependency manifests will not be modified.
6. What temporary files will be cleaned up afterward, and what evidence artifacts will be preserved.

## Workflow Mismatches

Follow the requested workflow exactly. If an exact requested locator is missing on an external or production site:

1. Collect nearby candidate links, buttons, or controls.
2. Do not silently choose a closest match unless the user allowed that.
3. Report the mismatch with the requested text, available candidates, current URL, and screenshot if possible.

## Playwright Guidance

Use resilient locators that reflect user intent: roles, labels, text, placeholders, and test IDs before brittle CSS selectors. When debugging CSS, evaluate computed styles in the page instead of guessing from source files.

Useful checks:

```ts
page.on('console', msg => consoleMessages.push({ type: msg.type(), text: msg.text() }));
page.on('requestfailed', request => failedRequests.push({
  url: request.url(),
  method: request.method(),
  failure: request.failure()?.errorText,
}));

const element = page.getByRole('button', { name: /contact us/i });
await element.screenshot({ path: 'artifacts/contact-button.png' });
const styles = await element.evaluate(node => {
  const computed = window.getComputedStyle(node);
  const rect = node.getBoundingClientRect();
  return {
    display: computed.display,
    color: computed.color,
    backgroundColor: computed.backgroundColor,
    borderRadius: computed.borderRadius,
    font: computed.font,
    height: rect.height,
    width: rect.width,
  };
});
```

When a repeatable test scaffold would help, use `scripts/create_playwright_workflow.py`. For deeper browser-debugging recipes, read `references/playwright-debugging.md`.

## Reporting

Summarize findings in this order:

1. What workflow was tested.
2. What evidence was captured.
3. What was broken or risky, with file/selector references when available.
4. What changed.
5. How it was verified.
6. Screenshot, video, or trace artifact paths when available.
7. If blocked during loading, what readiness signals were awaited and for how long.
8. Remaining risks or actions requiring user approval.
