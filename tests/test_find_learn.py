import json
from pathlib import Path

import find_learn


def make_learn(cache: Path, marketplace: str, version: str) -> Path:
    root = cache / marketplace / "learn" / version
    (root / "scripts").mkdir(parents=True)
    (root / "scripts" / "md_log.py").write_text("# stub\n")
    (root / ".claude-plugin").mkdir()
    (root / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "learn", "version": version}))
    return root


def test_find_prefers_env_override(tmp_path):
    make_learn(tmp_path, "course-prep", "0.2.0")
    override = make_learn(tmp_path / "elsewhere", "x", "0.0.1")
    assert find_learn.find_learn_root(tmp_path, {"COURSE_PREP_LEARN_ROOT": str(override)}) == override


def test_find_picks_highest_semver(tmp_path):
    make_learn(tmp_path, "learn", "0.1.2")
    make_learn(tmp_path, "course-prep", "0.2.0")
    best = make_learn(tmp_path, "course-prep", "0.10.0")
    assert find_learn.find_learn_root(tmp_path, {}) == best


def test_find_ignores_dirs_without_md_log(tmp_path):
    (tmp_path / "m" / "learn" / "9.9.9").mkdir(parents=True)
    assert find_learn.find_learn_root(tmp_path, {}) is None


def test_version_ok_rejects_old(tmp_path):
    assert find_learn.version_ok(make_learn(tmp_path, "learn", "0.1.2")) is False
    assert find_learn.version_ok(make_learn(tmp_path, "cp", "0.2.0")) is True
