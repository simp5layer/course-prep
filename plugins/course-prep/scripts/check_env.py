#!/usr/bin/env python3
"""Check (and with --fix, install) everything course-prep needs on macOS.

  check_env.py            report what is missing and what would be done
  check_env.py --fix      do it: Homebrew packages, the Python venv, Playwright MCP

Prints JSON {report, actions, restart_required, manual_steps}.
Exit 0 = ready, 3 = restart Claude Code and run course-init again,
4 = a step the user must do by hand (shown in manual_steps).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import find_learn  # noqa: E402

HOME = Path.home()
PROFILE_DIR = HOME / ".course-prep" / "playwright-profile"
VENV_DIR = HOME / ".course-prep" / "venv"
PACKAGE = "@playwright/mcp"
BREW_INSTALLER = ["/bin/bash", "-c",
                  '$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)']
SCOPES = {"user": "user", "project": "project", "local": "local"}


def parse_mcp_get(text: str) -> dict:
    info = {"present": False, "scope": None, "version_spec": None, "user_data_dir": None}
    if not re.search(r"^\s*Args:|^\s*Command:", text, re.M):
        return info
    info["present"] = True
    scope = re.search(r"^\s*Scope:\s*(\w+)", text, re.M)
    if scope:
        info["scope"] = SCOPES.get(scope.group(1).lower())
    args = re.search(r"^\s*Args:\s*(.*)$", text, re.M)
    tokens = args.group(1).split() if args else []
    for i, token in enumerate(tokens):
        m = re.fullmatch(r"@playwright/mcp(?:@(\S+))?", token)
        if m:
            info["version_spec"] = m.group(1)
        if token == "--user-data-dir" and i + 1 < len(tokens):
            info["user_data_dir"] = tokens[i + 1]
    return info


def _semver(text):
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", text or "")
    return tuple(int(x) for x in m.groups()) if m else None


def is_outdated(version_spec, latest) -> bool:
    if version_spec == "latest":
        return False
    if version_spec is None:
        return True
    have, want = _semver(version_spec), _semver(latest)
    return have is not None and want is not None and have < want


def _run(cmd) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return subprocess.CompletedProcess(cmd, 127, "", str(exc))


def _which(name):
    return shutil.which(name) or next(
        (str(p) for p in (Path("/opt/homebrew/bin") / name, Path("/usr/local/bin") / name) if p.exists()), None)


def check_all() -> dict:
    report = {}
    mcp_text = _run(["claude", "mcp", "get", "playwright"])
    mcp = parse_mcp_get(mcp_text.stdout + mcp_text.stderr)
    latest = _run(["npm", "view", PACKAGE, "version"]).stdout.strip() or None
    args_text = mcp_text.stdout
    has_chrome = Path("/Applications/Google Chrome.app").exists()
    needs_chromium = mcp["present"] and not has_chrome and "--browser" not in args_text
    if not mcp["present"]:
        detail = "not installed"
    elif is_outdated(mcp["version_spec"], latest):
        detail = f"outdated ({mcp['version_spec'] or 'no version tag'}; latest {latest})"
    elif needs_chromium:
        detail = "no Google Chrome: needs --browser chromium"
    else:
        detail = f"ok ({mcp['version_spec']}, {mcp['scope']} scope)"
    report["playwright"] = {"ok": detail.startswith("ok"), "detail": detail, "mcp": mcp}
    report["brew"] = {"ok": _which("brew") is not None, "detail": _which("brew") or "missing"}
    report["node"] = {"ok": _which("npx") is not None, "detail": _which("npx") or "missing"}
    report["chrome"] = {"ok": has_chrome, "detail": "Google Chrome" if has_chrome else "no Google Chrome"}
    venv_py = VENV_DIR / "bin" / "python"
    venv_ok = venv_py.exists() and _run([str(venv_py), "-c", "import pypdf"]).returncode == 0
    report["venv_pypdf"] = {"ok": venv_ok, "detail": str(VENV_DIR) if venv_ok else "missing"}
    for name in ("pdftotext", "ffmpeg"):
        report[name] = {"ok": _which(name) is not None, "detail": _which(name) or "missing"}
    has_obsidian = Path("/Applications/Obsidian.app").exists()
    report["obsidian"] = {"ok": has_obsidian, "detail": "installed" if has_obsidian else "missing"}
    root = find_learn.find_learn_root()
    learn_ok = root is not None and find_learn.version_ok(root)
    report["learn"] = {"ok": learn_ok, "detail": str(root) if learn_ok else (
        "missing" if root is None else "older than 0.2.0")}
    return report


def _action(cmd, why, needs_restart=False, manual=False):
    return {"cmd": cmd, "why": why, "needs_restart": needs_restart, "manual": manual}


def plan_fixes(report: dict) -> list:
    actions = []
    has_brew = report["brew"]["ok"]
    if not has_brew:
        actions.append(_action(BREW_INSTALLER, "Homebrew installs the other tools (asks for your Mac password)",
                               manual=True))
    for key, formula in (("node", ["node"]), ("pdftotext", ["poppler"]), ("ffmpeg", ["ffmpeg"]),
                         ("obsidian", ["--cask", "obsidian"])):
        if not report[key]["ok"]:
            actions.append(_action(["brew", "install", *formula], f"{key} is missing", manual=not has_brew))
    if not report["venv_pypdf"]["ok"]:
        actions.append(_action(["python3", "-m", "venv", str(VENV_DIR)], "private Python for course-prep"))
        actions.append(_action([str(VENV_DIR / "bin" / "pip"), "install", "--quiet", "pypdf"],
                               "pypdf splits textbook PDFs into chapters"))
    pw = report["playwright"]
    if not pw["ok"]:
        mcp = pw.get("mcp") or {}
        if mcp.get("present"):
            actions.append(_action(["claude", "mcp", "remove", "playwright", "-s", mcp.get("scope") or "user"],
                                   f"Playwright MCP {pw['detail']}"))
        add = ["claude", "mcp", "add", "--scope", "user", "playwright", "--",
               "npx", "-y", f"{PACKAGE}@latest", "--user-data-dir", mcp.get("user_data_dir") or str(PROFILE_DIR)]
        if not report["chrome"]["ok"]:
            add += ["--browser", "chromium"]
        actions.append(_action(add, "Playwright MCP drives the browser for Coursera", needs_restart=True))
        if not report["chrome"]["ok"]:
            actions.append(_action(["npx", "-y", f"{PACKAGE}@latest", "install-browser", "chromium"],
                                   "no Google Chrome, so Playwright uses its own Chromium"))
    if not report["learn"]["ok"]:
        actions.append(_action(["/plugin", "install", "learn@course-prep"],
                               f"the learn plugin is {report['learn']['detail']}", manual=True))
    return actions


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fix", action="store_true", help="install what is missing")
    parser.add_argument("--dry-run", action="store_true", help="only report (the default)")
    args = parser.parse_args(argv)
    report = check_all()
    actions = plan_fixes(report)
    manual = [a for a in actions if a["manual"]]
    restart = False
    if args.fix and not args.dry_run:
        for action in actions:
            if action["manual"]:
                continue
            result = _run(action["cmd"]) if action["cmd"][0] != "npx" else subprocess.run(
                action["cmd"], capture_output=True, text=True)
            action["exit"] = result.returncode
            if result.returncode != 0:
                action["error"] = (result.stderr or result.stdout)[-500:]
                manual.append(action)
                break
            restart = restart or action["needs_restart"]
    else:
        restart = any(a["needs_restart"] for a in actions)
    print(json.dumps({"report": report, "actions": actions, "restart_required": restart,
                      "manual_steps": manual}, indent=2))
    if manual:
        return 4
    return 3 if restart else 0


if __name__ == "__main__":
    sys.exit(main())
