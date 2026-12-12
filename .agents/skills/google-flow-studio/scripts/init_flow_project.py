#!/usr/bin/env python3
"""Initialize a structured Google Flow + HyperFrames video project directory."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")
    if not slug:
        raise ValueError("Project slug cannot be empty after sanitization.")
    return slug


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scaffold a local project folder for Google Flow clips and HyperFrames assembly."
    )
    parser.add_argument("--slug", required=True, help="Project folder slug (kebab-case).")
    parser.add_argument("--title", default="Untitled Video", help="Human-readable video title.")
    parser.add_argument(
        "--aspect",
        choices=("9:16", "16:9", "1:1"),
        default="9:16",
        help="Target aspect ratio (default: 9:16).",
    )
    parser.add_argument("--scenes", type=int, default=5, help="Initial number of storyboard scenes.")
    parser.add_argument(
        "--root",
        default="output/flow-projects",
        help="Base directory relative to workspace root (default: output/flow-projects).",
    )
    parser.add_argument("--output", help="Optional path to write JSON summary result.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        slug = slugify(args.slug)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.scenes < 1 or args.scenes > 30:
        print("Error: --scenes must be between 1 and 30.", file=sys.stderr)
        return 1

    dimensions = {
        "9:16": {"width": 1080, "height": 1920},
        "16:9": {"width": 1920, "height": 1080},
        "1:1": {"width": 1080, "height": 1080},
    }[args.aspect]

    project_dir = Path(args.root) / slug
    subdirs = ["clips", "frames", "audio", "hyperframes", "exports"]
    for sub in subdirs:
        (project_dir / sub).mkdir(parents=True, exist_ok=True)

    storyboard_path = project_dir / "storyboard.json"
    if not storyboard_path.exists():
        storyboard = {
            "slug": slug,
            "title": args.title,
            "aspect_ratio": args.aspect,
            "resolution": dimensions,
            "fps": 30,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "google_flow_project_url": "",
            "visual_identity": {
                "hook_card": "",
                "accent_color": "#FFD426",
                "stamp": "",
                "cta": "",
            },
            "scenes": [
                {
                    "index": idx,
                    "role": "hook" if idx == 1 else ("cta" if idx == args.scenes else "body"),
                    "mode": "Text to Video",
                    "prompt": "",
                    "narration": "",
                    "clip_file": f"clips/scene_{idx:02d}.mp4",
                    "duration_sec": 5.0,
                }
                for idx in range(1, args.scenes + 1)
            ],
        }
        storyboard_path.write_text(json.dumps(storyboard, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    summary = {
        "status": "ok",
        "project_dir": str(project_dir),
        "storyboard": str(storyboard_path),
        "aspect_ratio": args.aspect,
        "resolution": dimensions,
        "subdirs": subdirs,
    }

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
