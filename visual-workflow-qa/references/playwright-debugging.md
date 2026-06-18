# Playwright Debugging Reference

## Setup Discovery

Check for existing scripts and packages before adding anything:

```bash
rg --files -g 'package.json' -g 'playwright.config.*' -g 'tests/**' -g 'e2e/**'
```

Prefer the repository's package manager and existing test layout. If Playwright is absent, ask for permission before installing dependencies when local rules require it.

Install or run Playwright only in the current workspace. Do not use global installs. Do not modify `package.json`, lockfiles, or project dependency manifests only for browser QA unless the user explicitly approves it.

For temporary one-off testing, prefer commands that avoid changing dependency manifests, such as `npx playwright ...`, after confirming that any required downloads or installs are allowed by the user and local rules.

Do not replace Playwright with a hand-written Chrome DevTools Protocol or WebSocket client. If no supported automation tool is available, stop and ask for approval to use or install a workspace-local tool.

Before any browser attempt, complete this preflight:

- Confirm local rules and handoff docs have been read.
- Confirm a supported automation tool is available.
- Confirm whether the intended command may download packages or browsers.
- Confirm whether the command will modify `package.json`, lockfiles, or dependency manifests.

If the preflight fails, do not create or edit temporary runner scripts. Ask for approval with one exact command, or report the blocker.

## Browser Session Isolation

Start each workflow in a new Playwright browser context, which is equivalent to a clean logged-out/incognito session. Do not use the user's normal browser profile, persisted cookies, localStorage, or existing login state unless the user explicitly asks for that.

## Local And Plugin-Heavy Readiness

For local URLs (`localhost`, `127.0.0.1`, `*.local`) and plugin-heavy WordPress/WooCommerce apps, do not use `networkidle` alone as readiness proof. After login, route changes, or dashboard navigation, wait up to 45-60 seconds for app-specific signals before declaring the workflow blocked. Prefer:

- target control becomes visible
- skeleton/loading placeholders disappear
- dashboard or workspace container is populated
- expected route, page heading, or view title appears

Use short polling around these signals rather than one long blind sleep. If loading blocks the run, report which signals were awaited, the timeout used, the last visible state, URL, screenshot path, console issues, and failed requests.



## Run Discipline

Use a predictable loop:

1. Run the workflow once with milestone logs.
2. If the failure is environmental or ambiguous, do one diagnostic retry.
3. Stop and report evidence. Do not repeatedly patch temporary `.js`, `.mjs`, or test files.

Prefer replacing a temporary runner once with a known-good template over incremental edits. If that still fails, report the failure classification instead of continuing to repair the runner.

Useful milestone log names:

- `launching browser`
- `opening page`
- `checking heading`
- `finding control`
- `clicking control`
- `capturing screenshot`
- `closing browser`

## Locator Mismatches

For user-specified text, try the exact locator first. If it is absent, collect candidates and report workflow drift instead of silently clicking a similar control.

Candidate collection example:

```ts
const candidates = await page.locator('a, button, [role="link"], [role="button"]').evaluateAll((nodes) =>
  nodes.map((node) => ({
    text: node.textContent?.trim() || '',
    role: node.getAttribute('role') || node.tagName.toLowerCase(),
    href: node instanceof HTMLAnchorElement ? node.href : null,
  })).filter((item) => item.text)
);
```

Report the requested text, candidates, current URL, and screenshot path. Do not click a closest match unless the user allowed that behavior.

## Evidence To Capture

For each meaningful step, capture:

- URL after the action.
- Screenshot path.
- Video path when recording is enabled.
- Console errors and warnings.
- Failed network request URL, method, and error.
- Locator used for the primary element.
- Computed styles and bounding box for visually suspicious elements.

Use videos for QA walkthrough evidence. Prefer retaining videos on failure by default; use full video recording when the user wants a screen-recording style artifact for successful runs too:

```bash
npx playwright test path/to/spec --video retain-on-failure
npx playwright test path/to/spec --video on
```

## Actual Screen Recording

For the most natural QA walkthrough, prefer a headed browser plus an OS-level screen recorder when the environment supports it and permission is available. This captures the browser as a user would see it. If DevTools or terminal output must be visible in the recording, use actual screen recording rather than Playwright page video.

Do not silently substitute Playwright page video for actual screen recording. If OS-level screen recording is unavailable or would require new permissions, state that limitation clearly before or in the final report, label the artifact as Playwright page video, and provide console/network proof as separate artifacts such as JSON evidence, trace, or HTML report.

## Human-Readable Video

Whenever video recording is enabled, optimize for reviewability instead of raw speed by default:

- Use `--video on` so passing runs keep a recording when the user asks for a recording.
- Add short pauses after page loads, before important clicks, after important clicks, and on final states.
- Do not inject visual overlays into the tested page unless the user explicitly asks for that. Keep the recording looking like a real user browsing the site.
- Provide console/network proof as separate evidence: final report, JSON attachment, Playwright trace, or HTML report. Playwright page video does not show DevTools console by itself.
- Use Playwright `slowMo` or explicit `page.waitForTimeout(...)` pauses for recorded runs.
- Keep pauses modest: about 300-700 ms between actions and 1000-1500 ms on important final states.
- Do not use fast Playwright-style recordings unless the user explicitly asks for speed or machine-oriented traces.

Example one-off runner settings:

```ts
test.use({
  video: 'on',
  launchOptions: { slowMo: 250 },
});
```

Use traces when a workflow is flaky or multi-step:

```bash
npx playwright test path/to/spec --trace on
```

For generated or temporary specs, set video recording in the test options when there is no project config to rely on:

```ts
test.use({ video: 'retain-on-failure' });
```

## Visual Debugging Checklist

Compare the affected element against a known-good element or design-system component:

- token mismatch: color, spacing, radius, typography, shadow
- CSS specificity or cascade override
- missing state styles: hover, focus-visible, active, disabled, loading
- responsive media query mismatch
- parent overflow, flex/grid compression, or min-width issue
- z-index or stacking context issue
- browser default style leaking through
- asset loading failure or font fallback

## DOM And Style Inspection

Use page evaluation for precise browser truth:

```ts
async function inspectLocator(locator) {
  return locator.evaluate((node) => {
    const computed = window.getComputedStyle(node);
    const rect = node.getBoundingClientRect();
    return {
      tagName: node.tagName,
      text: node.textContent?.trim(),
      className: node.getAttribute('class'),
      id: node.getAttribute('id'),
      role: node.getAttribute('role'),
      rect: {
        x: rect.x,
        y: rect.y,
        width: rect.width,
        height: rect.height,
      },
      styles: {
        display: computed.display,
        position: computed.position,
        color: computed.color,
        backgroundColor: computed.backgroundColor,
        border: computed.border,
        borderRadius: computed.borderRadius,
        boxShadow: computed.boxShadow,
        font: computed.font,
        padding: computed.padding,
        margin: computed.margin,
      },
    };
  });
}
```

## Safe Form Testing

Use fake data unless the user supplies approved test data:

- Name: `Visual QA Test`
- Email: `visual.qa@example.test`
- Phone: `+15550100000`
- Message: `Automated visual QA test submission. Please ignore.`

Before clicking a final submit button on a non-local site, confirm that submission is allowed unless the user has already granted that permission.

## Workflow Scaffold JSON

`scripts/create_playwright_workflow.py` accepts JSON like this:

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

Supported actions: `goto`, `click`, `fill`, `fill_placeholder`, `screenshot`, `inspect`, `wait_for_url`, and `assert_visible`.

## Viewports

Use project-specific breakpoints when known. Otherwise start with:

- Desktop: 1440x900
- Tablet: 768x1024
- Mobile: 390x844

For layout bugs, capture before and after screenshots at every viewport that can reproduce the problem.
