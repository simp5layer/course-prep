#!/usr/bin/env python3
"""Save still frames from a lecture video at given times, for Claude to read.

  grab_frames.py --video sources/lectures/mod-08/video/03.mp4 --at 00:03:12 --at 00:05:40 \
                 --out-dir sources/lectures/mod-08/frames
"""
import argparse
import subprocess
import sys
from pathlib import Path


def frame_name(ts: str) -> str:
    return "frame-" + ts.replace(":", "-") + ".jpg"


def ffmpeg_cmd(video: Path, ts: str, out: Path) -> list:
    return ["ffmpeg", "-y", "-ss", ts, "-i", str(video), "-frames:v", "1", "-q:v", "2", str(out)]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--video", required=True)
    parser.add_argument("--at", action="append", required=True, help="timestamp, e.g. 00:03:12")
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args(argv)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    failed = 0
    for ts in args.at:
        out = out_dir / frame_name(ts)
        result = subprocess.run(ffmpeg_cmd(Path(args.video), ts, out), capture_output=True, text=True)
        if result.returncode != 0 or not out.exists():
            failed += 1
            print(f"failed at {ts}: {result.stderr[-300:]}", file=sys.stderr)
        else:
            print(out)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
