#!/usr/bin/env python3
"""Static launch-evidence checks for Safe Redirect Manager.

This verifier intentionally avoids WordPress, Composer, npm, and network access so it
can run in constrained CI and from Otto's low-disk cron environment. It does not
replace the legacy WordPress/PHPUnit suite. It locks the public package metadata and
docs evidence that a reviewer needs before release/install-smoke work.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(relative_path: str) -> str:
    path = ROOT / relative_path
    if not path.exists():
        raise AssertionError(f"Missing required file: {relative_path}")
    return path.read_text(encoding="utf-8")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def parse_plugin_header(text: str) -> dict[str, str]:
    header: dict[str, str] = {}
    for line in text.splitlines()[:30]:
        match = re.match(r"\s*\*\s*([^:]+):\s*(.+?)\s*$", line)
        if match:
            header[match.group(1).strip()] = match.group(2).strip()
    return header


def main() -> int:
    plugin = read("safe-redirect-manager.php")
    readme = read("readme.txt")
    markdown_readme = read("README.md")
    launch_doc = read("docs/launch-evidence.md")
    workflow = read(".github/workflows/launch-evidence.yml")

    header = parse_plugin_header(plugin)
    require(header.get("Plugin Name") == "Safe Redirect Manager", "Plugin name header drifted")
    require(header.get("Version") == "1.9.2", "Plugin version header drifted from 1.9.2")
    require(header.get("Text Domain") == "safe-redirect-manager", "Text domain header missing or wrong")
    require(header.get("License") == "GPLv2 or later", "License header missing or wrong")

    require("=== Safe Redirect Manager ===" in readme, "WordPress readme title missing")
    require("Stable tag: trunk" in readme, "WordPress readme stable tag changed unexpectedly")
    require("Tested up to: 5.0" in readme, "WordPress tested-up-to metadata changed unexpectedly")
    require("= 1.9.2 =" in readme, "Readme changelog does not include current plugin version")
    require("SQL injection" in readme, "Security-fix changelog context missing")

    php_files = sorted(
        path.relative_to(ROOT).as_posix()
        for path in ROOT.rglob("*.php")
        if ".git" not in path.parts and "vendor" not in path.parts
    )
    require(len(php_files) >= 6, f"Expected at least 6 tracked PHP files, found {len(php_files)}")
    for relative_path in php_files:
        text = read(relative_path)
        require(text.lstrip().startswith("<?php"), f"{relative_path} does not start with <?php")

    require("Launch evidence" in markdown_readme, "README does not link launch evidence")
    require("GitHub Actions" in markdown_readme, "README does not name the replacement CI surface")
    require("legacy WordPress/PHPUnit suite" in launch_doc, "Launch doc must separate static CI from legacy PHPUnit")
    require("not a release" in launch_doc.lower(), "Launch doc must state CI evidence is not release approval")
    require("No tag, GitHub Release, WordPress.org publish" in launch_doc, "Launch doc must preserve release/publish gate")
    require("tools/validate-launch-evidence.py" in workflow, "Workflow must run this verifier")
    require("php -l" in workflow, "Workflow must run PHP syntax checks")
    require("push:" not in workflow, "Workflow should not run on direct pushes in this PR")

    print("Safe Redirect Manager launch-evidence validation passed")
    print(f"Checked PHP files: {len(php_files)}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as error:
        print(f"validation failed: {error}", file=sys.stderr)
        raise SystemExit(1)
