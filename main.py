#!/usr/bin/env python3
"""Entrypoint for the Astral Age Sprint entry.

Copies the pre-rendered keyframes sheet (keyframes.jpg, made from
video.mp4 with the exact ffmpeg commands in the kit's RULES.txt) to
/output/entry.png and prints its path. Standard library only.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "keyframes.jpg")
    if not os.path.exists(src):
        raise SystemExit(f"keyframes.jpg not found next to {__file__}")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, out)
    print(out)


if __name__ == "__main__":
    main()
