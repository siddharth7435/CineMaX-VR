#!/usr/bin/env python3
"""Validate Prompt 01.1 documentation presence and key architecture consistency."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "AUDIO_PIPELINE_DESIGN.md",
    "HEAD_TRACKING_DESIGN.md",
    "BUILD_TOOLCHAIN.md",
    "PERFORMANCE_VALIDATION.md",
    "CI_STRATEGY.md",
    "PROMPT_01_1_REVIEW_REPORT.md",
    "ARCHITECTURE.md",
    "TECH_DECISIONS.md",
    "TECH_RESEARCH.md",
    "PERFORMANCE_PLAN.md",
    "DEVELOPMENT_ROADMAP.md",
    "RISK_REGISTER.md",
    "TEST_STRATEGY.md",
    "KNOWN_ISSUES.md",
    "TASK_STATUS.md",
    "FINAL_RESEARCH_REPORT.md",
    "README.md",
    "DRIVE_INDEX.md",
    ".github/workflows/android-build.yml",
]
errors: list[str] = []
contents: dict[str, str] = {}
for name in REQUIRED:
    p = ROOT / name
    if not p.is_file():
        errors.append(f"missing required file: {name}")
    else:
        try:
            contents[name] = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"not UTF-8 text: {name}")

if not errors:
    # Ensure each newly requested deliverable is discoverable from the Drive index.
    index = contents["DRIVE_INDEX.md"]
    for name in REQUIRED[:6]:
        if name not in index:
            errors.append(f"Drive index does not list new document {name}")

    # Guard the major cross-document architecture decisions against regression.
    decisions = {
        "Media3 movie audio ownership": ("AUDIO_PIPELINE_DESIGN.md", "Media3-managed"),
        "Cardboard primary tracker": ("HEAD_TRACKING_DESIGN.md", "Cardboard-managed tracking only"),
        "3DoF scope": ("HEAD_TRACKING_DESIGN.md", "3DoF rotational tracking"),
        "AGP pin": ("BUILD_TOOLCHAIN.md", "9.2.0"),
        "Gradle pin": ("BUILD_TOOLCHAIN.md", "9.4.1"),
        "performance target status": ("PERFORMANCE_VALIDATION.md", "not measured"),
    }
    for label, (doc, needle) in decisions.items():
        if needle.casefold() not in contents[doc].casefold():
            errors.append(f"missing {label} marker in {doc}: {needle}")

    # Internal Markdown links must point to an existing repository file (anchors ignored).
    for doc, text in contents.items():
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", text):
            target = target.strip().split("#", 1)[0]
            if not target or "://" in target or target.startswith("mailto:"):
                continue
            if not (ROOT / target).exists():
                errors.append(f"broken local link in {doc}: {target}")

    workflow = contents[".github/workflows/android-build.yml"]
    for marker in ("REQUESTED_MODE", "assembleDebug", "if-no-files-found: error", "build_ready"):
        if marker not in workflow:
            errors.append(f"workflow missing required behavior marker: {marker}")

if errors:
    print("Documentation validation failed:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)

print(f"Documentation validation passed: {len(REQUIRED)} required files checked; local links and decision markers are consistent.")
