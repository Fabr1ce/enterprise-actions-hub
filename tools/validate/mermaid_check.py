"""Render every ```mermaid block in tracked Markdown with the pinned mermaid-cli.

Exit 0 when every diagram renders, 1 when any diagram fails, 77 (blocked) when
mmdc or its headless browser is unavailable. Rendered output goes to the
gitignored .scratch/mermaid/ folder and is not committed.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from validate.consistency import list_files

MMDC = Path("tools/mermaid/node_modules/.bin/mmdc")
BLOCK_RE = re.compile(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
BLOCKED = 77


def blocks(root: Path) -> list[tuple[str, int, str]]:
    found = []
    for rel in list_files(root):
        if not rel.endswith(".md"):
            continue
        text = (root / rel).read_text(encoding="utf-8")
        for n, m in enumerate(BLOCK_RE.finditer(text), start=1):
            found.append((rel, n, m.group(1)))
    return found


def main() -> int:
    root = Path(".")
    diagrams = blocks(root)
    if not diagrams:
        print("checked 0 mermaid diagrams")
        return 0
    if not MMDC.exists():
        print(f"blocked: {MMDC} is not installed")
        return BLOCKED
    work = root / ".scratch" / "mermaid"
    work.mkdir(parents=True, exist_ok=True)
    # Chrome's own sandbox needs kernel features the agent sandbox does not provide.
    # Diagrams are first-party specification text, so rendering without it is acceptable.
    cfg = work / "puppeteer.json"
    cfg.write_text(json.dumps({"args": ["--no-sandbox"], "headless": "shell"}))
    env = dict(os.environ)
    failed = 0
    for rel, n, body in diagrams:
        src = work / f"{rel.replace('/', '__')}.{n}.mmd"
        src.write_text(body, encoding="utf-8")
        proc = subprocess.run(
            [str(MMDC), "-q", "-p", str(cfg), "-i", str(src), "-o", str(src.with_suffix(".svg"))],
            capture_output=True, text=True, env=env, timeout=600,
        )
        text = (proc.stdout + proc.stderr).strip()
        if proc.returncode != 0:
            if re.search(r"Could not find (Chrome|chrome-headless-shell|expected browser)|Failed to launch", text):
                print(f"blocked: headless browser unavailable for mermaid-cli: {text.splitlines()[-1] if text else ''}")
                return BLOCKED
            failed += 1
            print(f"FAIL {rel} diagram {n}: {text.splitlines()[-1] if text else 'error'}")
        else:
            print(f"PASS {rel} diagram {n}")
    print(f"checked {len(diagrams)} mermaid diagrams, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
