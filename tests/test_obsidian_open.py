import json
from pathlib import Path

import obsidian_open


def test_register_creates_registry(tmp_path):
    registry = tmp_path / "obsidian" / "obsidian.json"
    vault = tmp_path / "chem" / "Vault"
    vault.mkdir(parents=True)
    vault_id, added = obsidian_open.register_vault(registry, vault)
    assert added is True
    assert len(vault_id) == 16 and int(vault_id, 16) >= 0
    data = json.loads(registry.read_text())
    assert data["vaults"][vault_id]["path"] == str(vault)
    assert isinstance(data["vaults"][vault_id]["ts"], int)


def test_register_is_idempotent(tmp_path):
    registry = tmp_path / "obsidian.json"
    vault = tmp_path / "Vault"
    vault.mkdir()
    first, _ = obsidian_open.register_vault(registry, vault)
    second, added = obsidian_open.register_vault(registry, vault)
    assert second == first
    assert added is False
    assert len(json.loads(registry.read_text())["vaults"]) == 1


def test_register_keeps_other_keys(tmp_path):
    registry = tmp_path / "obsidian.json"
    registry.write_text(json.dumps({
        "vaults": {"aaaaaaaaaaaaaaaa": {"path": "/other", "ts": 1, "open": True}},
        "frame": "hidden",
    }))
    vault = tmp_path / "Vault"
    vault.mkdir()
    obsidian_open.register_vault(registry, vault)
    data = json.loads(registry.read_text())
    assert data["frame"] == "hidden"
    assert data["vaults"]["aaaaaaaaaaaaaaaa"] == {"path": "/other", "ts": 1, "open": True}
    assert len(data["vaults"]) == 2


def test_open_uri_uses_vault_id(tmp_path):
    a = tmp_path / "chemistry" / "Vault"
    b = tmp_path / "physics" / "Vault"
    uri_a = obsidian_open.open_uri("1111111111111111", a, a / "Course Home.md")
    uri_b = obsidian_open.open_uri("2222222222222222", b, b / "Course Home.md")
    assert uri_a.startswith("obsidian://open?vault=1111111111111111&file=")
    assert uri_b.startswith("obsidian://open?vault=2222222222222222&file=")


def test_open_uri_quotes_spaces(tmp_path):
    vault = tmp_path / "Final Year" / "Vault"
    uri = obsidian_open.open_uri("abcdefabcdefabcd", vault, vault / "Module 2.md")
    assert uri == "obsidian://open?vault=abcdefabcdefabcd&file=Module%202"


def test_main_stops_when_obsidian_will_not_quit(tmp_path, monkeypatch, capsys):
    registry = tmp_path / "obsidian.json"
    vault = tmp_path / "Vault"
    vault.mkdir()
    note = vault / "Course Home.md"
    note.write_text("# home\n")
    launched = []
    monkeypatch.setattr(obsidian_open, "REGISTRY", registry)
    monkeypatch.setattr(obsidian_open, "obsidian_running", lambda: True)
    monkeypatch.setattr(obsidian_open, "quit_obsidian", lambda timeout_s=10: None)
    monkeypatch.setattr(obsidian_open.subprocess, "run", lambda cmd, **kw: launched.append(cmd))
    monkeypatch.delenv("COURSE_PREP_NO_LAUNCH", raising=False)
    code = obsidian_open.main(["--vault", str(vault), "--note", str(note)])
    assert code == 2
    assert not registry.exists()
    assert launched == []
    assert "Obsidian" in capsys.readouterr().err


def test_main_quits_registers_and_opens(tmp_path, monkeypatch, capsys):
    registry = tmp_path / "obsidian.json"
    vault = tmp_path / "Vault"
    vault.mkdir()
    note = vault / "Course Home.md"
    note.write_text("# home\n")
    state = {"running": True}
    launched = []
    monkeypatch.setattr(obsidian_open, "REGISTRY", registry)
    monkeypatch.setattr(obsidian_open, "obsidian_running", lambda: state["running"])
    monkeypatch.setattr(obsidian_open, "quit_obsidian", lambda timeout_s=10: state.update(running=False))
    monkeypatch.setattr(obsidian_open.subprocess, "run", lambda cmd, **kw: launched.append(cmd))
    monkeypatch.delenv("COURSE_PREP_NO_LAUNCH", raising=False)
    assert obsidian_open.main(["--vault", str(vault), "--note", str(note)]) == 0
    assert registry.exists()
    assert launched and launched[-1][0] == "open"
