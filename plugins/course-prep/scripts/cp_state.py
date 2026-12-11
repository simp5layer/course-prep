#!/usr/bin/env python3
"""Read and write a course workspace's state file: <workspace>/.course-prep/state.json.

  cp_state.py init --workspace W --course-url U     create the file if it is missing
  cp_state.py set  --workspace W key=value ...      dotted keys; values parsed as JSON, else text
  cp_state.py get  --workspace W key                print one value as JSON

The phase router (hooks/register.ts) reads `router` and `active_note` from this file.
"""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path


def state_file(ws: Path) -> Path:
    return Path(ws) / ".course-prep" / "state.json"


def load_state(ws: Path) -> dict:
    path = state_file(ws)
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(ws: Path, state: dict) -> None:
    path = state_file(ws)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".state-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def set_value(state: dict, dotted_key: str, value) -> dict:
    keys = dotted_key.split(".")
    node = state
    for key in keys[:-1]:
        if not isinstance(node.get(key), dict):
            node[key] = {}
        node = node[key]
    node[keys[-1]] = value
    return state


def get_value(state: dict, dotted_key: str):
    node = state
    for key in dotted_key.split("."):
        if not isinstance(node, dict) or key not in node:
            return None
        node = node[key]
    return node


def parse_value(text: str):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_init = sub.add_parser("init")
    p_init.add_argument("--workspace", required=True)
    p_init.add_argument("--course-url", required=True)
    p_set = sub.add_parser("set")
    p_set.add_argument("--workspace", required=True)
    p_set.add_argument("pairs", nargs="+")
    p_get = sub.add_parser("get")
    p_get.add_argument("--workspace", required=True)
    p_get.add_argument("key")
    args = parser.parse_args(argv)
    ws = Path(args.workspace).expanduser()

    if args.cmd == "init":
        if not state_file(ws).exists():
            save_state(ws, {
                "version": 1,
                "course_url": args.course_url,
                "router": True,
                "active_note": None,
                "active_module": None,
                "setup": {},
            })
        print(json.dumps(load_state(ws), indent=2))
        return 0

    state = load_state(ws)
    if args.cmd == "set":
        for pair in args.pairs:
            if "=" not in pair:
                print(f"not key=value: {pair}", file=sys.stderr)
                return 2
            key, raw = pair.split("=", 1)
            set_value(state, key, parse_value(raw))
        save_state(ws, state)
        return 0

    print(json.dumps(get_value(state, args.key)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
