#!/usr/bin/env python3
"""Lightweight repository documentation validation; does not compile Android."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md",
    "PROJECT_MASTER.md",
    "DEVICE_PROFILE.md",
    "FINAL_RESEARCH_REPORT.md",
    "ARCHITECTURE.md",
    "TECH_DECISIONS.md",
    "TECH_RESEARCH.md",
    "DEVELOPMENT_ROADMAP.md",
    "PERFORMANCE_PLAN.md",
    "PERFORMANCE_VALIDATION.md",
    "RISK_REGISTER.md",
    "TEST_STRATEGY.md",
    "TASK_STATUS.md",
    "KNOWN_ISSUES.md",
    "AUDIO_PIPELINE_DESIGN.md",
    "HEAD_TRACKING_DESIGN.md",
    "BUILD_TOOLCHAIN.md",
    "CI_STRATEGY.md",
    "PROMPT_01_1_REVIEW_REPORT.md",
    "DRIVE_INDEX.md",
    ".github/workflows/android-build.yml",
]

errors: list[str] = []
for name in REQUIRED:
    if not (ROOT / name).is_file():
        errors.append(f"Missing required file: {name}")

# Check Markdown heading presence and local Markdown link targets.
for path in ROOT.rglob("*.md"):
    if any(part in {".git", "node_modules", "build", "dist"} for part in path.parts):
        continue
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(f"Cannot read {path.relative_to(ROOT)}: {exc}")
        continue
    if not re.search(r"^#\s+\S", text, re.MULTILINE):
        errors.append(f"Missing top-level heading: {path.relative_to(ROOT)}")
    for raw in re.findall(r"(?<!!)\[[^\]]+\]\(([^)]+)\)", text):
        link = raw.strip().split()[0].strip("<>")
        parsed = urlparse(link)
        if parsed.scheme or link.startswith("#"):
            continue
        target = unquote(parsed.path).split("#", 1)[0]
        if not target:
            continue
        resolved = (path.parent / target).resolve()
        try:
            resolved.relative_to(ROOT)
        except ValueError:
            errors.append(f"Link escapes repository in {path.relative_to(ROOT)}: {link}")
            continue
        if not resolved.exists():
            errors.append(f"Broken local link in {path.relative_to(ROOT)}: {link}")

# Key acceptance assertions for review integrity and truthful CI semantics.
checks = {
    "AUDIO_PIPELINE_DESIGN.md": ["Media3-managed", "Oboe", "not yet compiled or measured"],
    "HEAD_TRACKING_DESIGN.md": ["Cardboard-managed tracking only", "3DoF", "not yet run on the target phone"],
    "BUILD_TOOLCHAIN.md": ["9.2.0", "9.4.1", "17"],
    "PERFORMANCE_VALIDATION.md": ["not measured", "Bluetooth", "frame"],
    "CI_STRATEGY.md": ["documentation-only", "assembleDebug", "fails"],
    "PROMPT_01_1_REVIEW_REPORT.md": ["READY WITH GATES", "Prompt 02", "not"],
}
for name, fragments in checks.items():
    file = ROOT / name
    if not file.exists():
        continue
    content = file.read_text(encoding="utf-8").lower()
    for fragment in fragments:
        if fragment.lower() not in content:
            errors.append(f"{name} missing required review assertion: {fragment}")

workflow = ROOT / ".github/workflows/android-build.yml"
if workflow.exists():
    content = workflow.read_text(encoding="utf-8")
    for fragment in ("mode=android", "inputs.mode", "Requested mode:", "assembleDebug", "android-36", "build-tools;36.0.0", "if-no-files-found: error"):
        if fragment not in content:
            errors.append(f"Workflow missing required build contract: {fragment}")

if errors:
    print("Documentation validation FAILED:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)

print(f"Documentation validation passed: {len(REQUIRED)} required files present; Markdown headings and local links checked.")
print("This is documentation validation only. It does not compile an Android app or APK.")
