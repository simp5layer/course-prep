import json
import subprocess
import sys
from pathlib import Path

import cp_state

SCRIPT = Path(cp_state.__file__)


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


def test_init_creates_defaults(tmp_path):
    r = run("init", "--workspace", str(tmp_path), "--course-url", "https://www.coursera.org/learn/x")
    assert r.returncode == 0, r.stderr
    state = json.loads((tmp_path / ".course-prep" / "state.json").read_text())
    assert state == {
        "version": 1,
        "course_url": "https://www.coursera.org/learn/x",
        "router": True,
        "active_note": None,
        "active_module": None,
        "setup": {},
    }


def test_init_keeps_existing_state(tmp_path):
    run("init", "--workspace", str(tmp_path), "--course-url", "u1")
    run("set", "--workspace", str(tmp_path), "active_module=4", "setup.login_ok=true")
    r = run("init", "--workspace", str(tmp_path), "--course-url", "u2")
    assert r.returncode == 0
    state = cp_state.load_state(tmp_path)
    assert state["active_module"] == 4
    assert state["setup"] == {"login_ok": True}
    assert state["course_url"] == "u1"


def test_set_dotted_key():
    assert cp_state.set_value({}, "setup.login_ok", True) == {"setup": {"login_ok": True}}


def test_set_parses_json_else_string(tmp_path):
    run("init", "--workspace", str(tmp_path), "--course-url", "u")
    run("set", "--workspace", str(tmp_path), "router=false", "active_note=/a b/Module 2.md")
    state = cp_state.load_state(tmp_path)
    assert state["router"] is False
    assert state["active_note"] == "/a b/Module 2.md"


def test_get_prints_json(tmp_path):
    run("init", "--workspace", str(tmp_path), "--course-url", "u")
    r = run("get", "--workspace", str(tmp_path), "router")
    assert json.loads(r.stdout) is True


def test_state_path_with_spaces(tmp_path):
    ws = tmp_path / "Final Year" / "course"
    ws.mkdir(parents=True)
    cp_state.save_state(ws, {"active_note": str(ws / "Vault" / "Module 2.md")})
    assert cp_state.load_state(ws)["active_note"].endswith("Vault/Module 2.md")


def test_load_missing_is_empty(tmp_path):
    assert cp_state.load_state(tmp_path) == {}
