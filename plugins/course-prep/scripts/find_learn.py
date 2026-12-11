#!/usr/bin/env python3
"""Find the installed `learn` plugin (its md_log.py and templates/lesson.md).

Prints the plugin's root folder. Exit 1 when none is found, 2 when it is older
than --min-version (default 0.2.0). COURSE_PREP_LEARN_ROOT overrides the search.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

DEFAULT_CACHE = Path.home() / ".claude" / "plugins" / "cache"


def _semver(text: str):
    m = re.match(r"^(\d+)\.(\d+)\.(\d+)", text)
    return tuple(int(x) for x in m.groups()) if m else None


def find_learn_root(cache_dir: Path = DEFAULT_CACHE, env: dict = None):
    env = os.environ if env is None else env
    override = env.get("COURSE_PREP_LEARN_ROOT")
    if override:
        return Path(override)
    best, best_version = None, None
    for md_log in Path(cache_dir).glob("*/learn/*/scripts/md_log.py"):
        root = md_log.parent.parent
        version = _semver(root.name)
        if version is None:
            continue
        if best_version is None or version > best_version:
            best, best_version = root, version
    return best


def version_ok(root: Path, minimum: str = "0.2.0") -> bool:
    try:
        manifest = json.loads((Path(root) / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    have = _semver(str(manifest.get("version", "")))
    return have is not None and have >= _semver(minimum)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--min-version", default="0.2.0")
    parser.add_argument("--cache-dir", default=str(DEFAULT_CACHE))
    args = parser.parse_args(argv)
    root = find_learn_root(Path(args.cache_dir))
    if root is None:
        print("learn plugin not found", file=sys.stderr)
        return 1
    print(root)
    if not version_ok(root, args.min_version):
        print(f"learn at {root} is older than {args.min_version}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
