#!/usr/bin/env python3
"""Open a course's Vault/ in Obsidian, on a given note, with no clicking.

  obsidian_open.py --vault <course>/Vault --note <course>/Vault/Module 1.md

Adds the vault to Obsidian's own vault list if needed (quitting Obsidian first
when it is running, because Obsidian rewrites that file and would drop the new
entry), then opens obsidian://open?vault=<id>&file=<note>, which shows the vault
in its own window. With COURSE_PREP_NO_LAUNCH=1 it registers and prints the URI
but neither quits nor launches Obsidian. macOS only.
"""
import argparse
import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import quote

REGISTRY = Path.home() / "Library" / "Application Support" / "obsidian" / "obsidian.json"


def _read_registry(registry: Path) -> dict:
    try:
        data = json.loads(Path(registry).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        data = {}
    if not isinstance(data.get("vaults"), dict):
        data["vaults"] = {}
    return data


def registered_id(registry: Path, vault_dir: Path):
    target = str(Path(vault_dir))
    for vault_id, entry in _read_registry(registry)["vaults"].items():
        if isinstance(entry, dict) and entry.get("path") == target:
            return vault_id
    return None


def register_vault(registry: Path, vault_dir: Path):
    """Return (vault_id, added). Creates the registry file when missing."""
    registry = Path(registry)
    existing = registered_id(registry, vault_dir)
    if existing:
        return existing, False
    data = _read_registry(registry)
    vault_id = secrets.token_hex(8)
    while vault_id in data["vaults"]:
        vault_id = secrets.token_hex(8)
    data["vaults"][vault_id] = {"path": str(Path(vault_dir)), "ts": int(time.time() * 1000)}
    registry.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=registry.parent, prefix=".obsidian-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(tmp, registry)
    return vault_id, True


def open_uri(vault_id: str, vault_dir: Path, note: Path) -> str:
    rel = Path(note).relative_to(Path(vault_dir)).as_posix()
    if rel.endswith(".md"):
        rel = rel[:-3]
    return f"obsidian://open?vault={vault_id}&file={quote(rel, safe='/')}"


def obsidian_running() -> bool:
    return subprocess.run(["pgrep", "-x", "Obsidian"], capture_output=True).returncode == 0


def quit_obsidian(timeout_s: int = 10) -> None:
    subprocess.run(["osascript", "-e", 'quit app "Obsidian"'], capture_output=True)
    deadline = time.time() + timeout_s
    while obsidian_running() and time.time() < deadline:
        time.sleep(0.3)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--vault", required=True)
    parser.add_argument("--note", required=True)
    args = parser.parse_args(argv)
    vault = Path(args.vault).expanduser().resolve()
    note = Path(args.note).expanduser().resolve()
    no_launch = os.environ.get("COURSE_PREP_NO_LAUNCH") == "1"

    (vault / ".obsidian").mkdir(parents=True, exist_ok=True)
    if not no_launch and registered_id(REGISTRY, vault) is None and obsidian_running():
        quit_obsidian()
        if obsidian_running():
            print("Obsidian did not close, so this course's vault could not be added to it. "
                  "Quit Obsidian (Cmd+Q) and run this step again.", file=sys.stderr)
            return 2
    vault_id, added = register_vault(REGISTRY, vault)
    uri = open_uri(vault_id, vault, note)
    print(json.dumps({"vault_id": vault_id, "registered": added, "uri": uri}))
    if not no_launch:
        subprocess.run(["open", uri], check=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
