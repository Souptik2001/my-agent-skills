#!/usr/bin/env python3
"""Create a Playwright workflow spec from a compact JSON description."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULT_VIEWPORTS = {
    "desktop": {"width": 1440, "height": 900},
    "mobile": {"width": 390, "height": 844},
}


def q(value: str) -> str:
    return json.dumps(value)


def matcher(value: str) -> str:
    if len(value) >= 2 and value.startswith("/") and value.rsplit("/", 1)[-1] in {"", "i", "g", "m", "u", "y", "gi", "ig"}:
        return value
    return q(value)


def emit_action(step: dict[str, Any], index: int, human_video: bool) -> list[str]:
    action = step.get("action")
    label = step.get("name") or step.get("note") or step.get("url") or step.get("text") or action or f"step-{index}"
    lines: list[str] = [f"    console.log({q(f'step {index}: {action} {label}')});"]

    if action == "goto":
        lines.append(f"    await page.goto({q(step['url'])});")
    elif action == "click":
        lines.append(f"    await page.getByRole({q(step.get('role', 'button'))}, {{ name: {matcher(step['name'])} }}).click();")
    elif action == "fill":
        lines.append(f"    await page.getByLabel({matcher(step['label'])}).fill({q(step['value'])});")
    elif action == "fill_placeholder":
        lines.append(f"    await page.getByPlaceholder({matcher(step['placeholder'])}).fill({q(step['value'])});")
    elif action == "screenshot":
        name = step.get("name", f"step-{index}")
        lines.append(f"    await page.screenshot({{ path: `artifacts/${{viewportName}}-{q(name)[1:-1]}.png`, fullPage: true }});")
    elif action == "inspect":
        locator = step.get("locator", "page.locator('body')")
        name = step.get("name", f"inspect-{index}")
        lines.append(f"    evidence[{q(name)}] = await inspectLocator({locator});")
    elif action == "wait_for_url":
        lines.append(f"    await expect(page).toHaveURL({matcher(step['url'])});")
    elif action == "assert_visible":
        lines.append(f"    await expect(page.getByText({matcher(step['text'])})).toBeVisible();")
    else:
        raise ValueError(f"Unsupported action at step {index}: {action!r}")

    if human_video:
        lines.append(f"    await pauseForVideo(page, {q(label)});")

    return lines


def build_spec(data: dict[str, Any]) -> str:
    title = data.get("title", "visual workflow")
    viewports = data.get("viewports", DEFAULT_VIEWPORTS)
    steps = data["steps"]
    human_video = bool(data.get("humanVideo", not data.get("fastVideo", False)))
    video_mode = "on" if human_video else "retain-on-failure"
    launch_options = "\n  launchOptions: { slowMo: 250 }," if human_video else ""
    human_video_literal = "true" if human_video else "false"

    viewport_literal = json.dumps(viewports, indent=2)
    body: list[str] = []
    for index, step in enumerate(steps, start=1):
        note = step.get("note")
        if note:
            body.append(f"    // {note}")
        body.extend(emit_action(step, index, human_video))

    body_text = "\n".join(body)
    return f"""import {{ expect, test, type Page }} from '@playwright/test';

const viewports = {viewport_literal} as const;
const HUMAN_VIDEO = {human_video_literal};

test.use({{
  video: {q(video_mode)},{launch_options}
}});

async function pauseForVideo(page: Page, label: string) {{
  if (!HUMAN_VIDEO) return;
  console.log('video pause: ' + label);
  await page.waitForTimeout(700);
}}

async function inspectLocator(locator) {{
  return locator.evaluate((node) => {{
    const computed = window.getComputedStyle(node);
    const rect = node.getBoundingClientRect();
    return {{
      tagName: node.tagName,
      text: node.textContent?.trim(),
      className: node.getAttribute('class'),
      id: node.getAttribute('id'),
      rect: {{
        x: rect.x,
        y: rect.y,
        width: rect.width,
        height: rect.height,
      }},
      styles: {{
        display: computed.display,
        color: computed.color,
        backgroundColor: computed.backgroundColor,
        border: computed.border,
        borderRadius: computed.borderRadius,
        boxShadow: computed.boxShadow,
        font: computed.font,
        padding: computed.padding,
        margin: computed.margin,
      }},
    }};
  }});
}}

for (const [viewportName, viewport] of Object.entries(viewports)) {{
  test({q(title)} + ` (${{viewportName}})`, async ({{ page }}, testInfo) => {{
    const consoleMessages: Array<{{ type: string; text: string }}> = [];
    const failedRequests: Array<{{ url: string; method: string; failure?: string }}> = [];
    const evidence: Record<string, unknown> = {{}};

    page.on('console', (msg) => consoleMessages.push({{ type: msg.type(), text: msg.text() }}));
    page.on('requestfailed', (request) => failedRequests.push({{
      url: request.url(),
      method: request.method(),
      failure: request.failure()?.errorText,
    }}));

    await page.setViewportSize(viewport);
{body_text}

    await testInfo.attach('browser-evidence', {{
      body: JSON.stringify({{ consoleMessages, failedRequests, evidence }}, null, 2),
      contentType: 'application/json',
    }});

    expect(failedRequests).toEqual([]);
  }});
}}
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workflow_json", type=Path, help="Path to workflow JSON")
    parser.add_argument("output", type=Path, help="Path for generated Playwright spec")
    args = parser.parse_args()

    data = json.loads(args.workflow_json.read_text())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(build_spec(data))
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
