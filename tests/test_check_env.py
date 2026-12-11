import check_env

PRESENT_LATEST = """playwright:
  Scope: User config (available in all your projects)
  Status: ✔ Connected
  Type: stdio
  Command: npx
  Args: -y @playwright/mcp@latest --user-data-dir /x/profile

To remove this server, run: claude mcp remove playwright -s user
"""

PINNED = """playwright:
  Scope: Project config (shared via .mcp.json)
  Status: ✔ Connected
  Type: stdio
  Command: npx
  Args: @playwright/mcp@0.0.40
"""

UNTAGGED = """playwright:
  Scope: Local config (private to you in this project)
  Status: ✔ Connected
  Type: stdio
  Command: npx
  Args: @playwright/mcp --browser chromium
"""

MISSING = 'No MCP server named "playwright". Configured servers: context7\n'


def ok_report(**overrides):
    report = {k: {"ok": True, "detail": ""} for k in
              ["playwright", "brew", "node", "chrome", "venv_pypdf", "pdftotext", "ffmpeg", "obsidian", "learn"]}
    report["playwright"]["mcp"] = check_env.parse_mcp_get(PRESENT_LATEST)
    for key, value in overrides.items():
        report[key] = value
    return report


def test_parse_present_latest():
    info = check_env.parse_mcp_get(PRESENT_LATEST)
    assert info == {"present": True, "scope": "user", "version_spec": "latest", "user_data_dir": "/x/profile"}


def test_parse_pinned():
    info = check_env.parse_mcp_get(PINNED)
    assert info["version_spec"] == "0.0.40"
    assert info["scope"] == "project"
    assert info["user_data_dir"] is None


def test_parse_untagged_is_none():
    info = check_env.parse_mcp_get(UNTAGGED)
    assert info["version_spec"] is None
    assert info["scope"] == "local"


def test_parse_missing():
    assert check_env.parse_mcp_get(MISSING) == {"present": False, "scope": None, "version_spec": None, "user_data_dir": None}


def test_outdated_rules():
    assert check_env.is_outdated("latest", "0.0.87") is False
    assert check_env.is_outdated(None, "0.0.87") is True
    assert check_env.is_outdated("0.0.40", "0.0.41") is True
    assert check_env.is_outdated("0.0.87", "0.0.87") is False


def test_plan_ready_is_empty():
    assert check_env.plan_fixes(ok_report()) == []


def test_plan_missing_playwright_needs_restart():
    report = ok_report(playwright={"ok": False, "detail": "missing", "mcp": check_env.parse_mcp_get(MISSING)})
    actions = check_env.plan_fixes(report)
    assert len(actions) == 1
    assert actions[0]["needs_restart"] is True
    assert actions[0]["cmd"] == ["claude", "mcp", "add", "--scope", "user", "playwright", "--",
                                 "npx", "-y", "@playwright/mcp@latest", "--user-data-dir",
                                 str(check_env.PROFILE_DIR)]


def test_plan_keeps_user_data_dir_on_update():
    pinned = check_env.parse_mcp_get(PINNED.replace("@0.0.40", "@0.0.40 --user-data-dir /keep/me"))
    report = ok_report(playwright={"ok": False, "detail": "outdated", "mcp": pinned})
    actions = check_env.plan_fixes(report)
    assert actions[0]["cmd"] == ["claude", "mcp", "remove", "playwright", "-s", "project"]
    assert actions[1]["cmd"][-2:] == ["--user-data-dir", "/keep/me"]
    assert actions[1]["needs_restart"] is True


def test_plan_no_chrome_uses_chromium():
    report = ok_report(chrome={"ok": False, "detail": "no Google Chrome"},
                       playwright={"ok": False, "detail": "missing", "mcp": check_env.parse_mcp_get(MISSING)})
    cmds = [a["cmd"] for a in check_env.plan_fixes(report)]
    assert cmds[0][-2:] == ["--browser", "chromium"]
    assert ["npx", "-y", "@playwright/mcp@latest", "install-browser", "chromium"] in cmds


def test_plan_no_brew_is_manual():
    report = ok_report(brew={"ok": False, "detail": "missing"}, ffmpeg={"ok": False, "detail": "missing"})
    actions = check_env.plan_fixes(report)
    assert actions[0]["manual"] is True
    assert "Homebrew/install" in " ".join(actions[0]["cmd"])
    assert all(a["manual"] for a in actions if a["cmd"][:2] == ["brew", "install"])


def test_plan_brew_installs():
    report = ok_report(ffmpeg={"ok": False, "detail": "missing"}, obsidian={"ok": False, "detail": "missing"},
                       pdftotext={"ok": False, "detail": "missing"}, node={"ok": False, "detail": "missing"})
    cmds = [a["cmd"] for a in check_env.plan_fixes(report)]
    assert ["brew", "install", "node"] in cmds
    assert ["brew", "install", "poppler"] in cmds
    assert ["brew", "install", "ffmpeg"] in cmds
    assert ["brew", "install", "--cask", "obsidian"] in cmds


def test_plan_venv():
    report = ok_report(venv_pypdf={"ok": False, "detail": "missing"})
    cmds = [a["cmd"] for a in check_env.plan_fixes(report)]
    assert cmds == [["python3", "-m", "venv", str(check_env.VENV_DIR)],
                    [str(check_env.VENV_DIR / "bin" / "pip"), "install", "--quiet", "pypdf"]]


def test_plan_old_learn_is_manual():
    report = ok_report(learn={"ok": False, "detail": "older than 0.2.0"})
    actions = check_env.plan_fixes(report)
    assert actions[0]["manual"] is True
    assert actions[0]["cmd"] == ["/plugin", "install", "learn@course-prep"]


# ---- fix runner (main) ----------------------------------------------------

import json as _json
import subprocess as _subprocess


def _fresh_mac_report():
    report = ok_report(node={"ok": False, "detail": "missing"}, chrome={"ok": False, "detail": "no Google Chrome"},
                       playwright={"ok": False, "detail": "missing", "mcp": check_env.parse_mcp_get(MISSING)})
    report["brew"] = {"ok": True, "detail": "/opt/homebrew/bin/brew", "on_path": True}
    return report


def _stub_run(monkeypatch, calls, missing=()):
    def fake_run(cmd, *args, **kwargs):
        calls.append((cmd, kwargs))
        if cmd[0] in missing:
            raise FileNotFoundError(cmd[0])
        return _subprocess.CompletedProcess(cmd, 0, "", "")
    monkeypatch.setattr(check_env.subprocess, "run", fake_run)


def test_fix_survives_missing_npx(monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(check_env, "check_all", _fresh_mac_report)
    _stub_run(monkeypatch, calls, missing=("npx",))
    code = check_env.main(["--fix"])
    out = _json.loads(capsys.readouterr().out)
    assert code in (3, 4)
    assert "actions" in out


def test_install_actions_have_no_timeout(monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(check_env, "check_all", _fresh_mac_report)
    _stub_run(monkeypatch, calls)
    check_env.main(["--fix"])
    brew_calls = [kw for cmd, kw in calls if cmd[1:3] == ["install", "node"]]
    assert brew_calls and brew_calls[0].get("timeout") is None


def test_actions_run_with_homebrew_on_path(monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(check_env, "check_all", _fresh_mac_report)
    _stub_run(monkeypatch, calls)
    check_env.main(["--fix"])
    env = calls[0][1].get("env") or {}
    assert env.get("PATH", "").split(":")[0] == "/opt/homebrew/bin"


def test_brew_install_uses_absolute_path():
    report = ok_report(ffmpeg={"ok": False, "detail": "missing"})
    report["brew"] = {"ok": True, "detail": "/opt/homebrew/bin/brew", "on_path": True}
    cmds = [a["cmd"] for a in check_env.plan_fixes(report)]
    assert ["/opt/homebrew/bin/brew", "install", "ffmpeg"] in cmds


def test_plan_brew_off_path_adds_shellenv():
    report = ok_report()
    report["brew"] = {"ok": True, "detail": "/opt/homebrew/bin/brew", "on_path": False}
    actions = check_env.plan_fixes(report)
    assert len(actions) == 1
    assert "brew shellenv" in " ".join(actions[0]["cmd"])
    assert ".zprofile" in " ".join(actions[0]["cmd"])
    assert actions[0]["needs_restart"] is True
    assert actions[0]["new_terminal"] is True
