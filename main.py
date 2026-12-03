#!/usr/bin/env python3
"""Entrypoint for the news-image-20261203 entry (Python 3.13, stdlib only).

The front page is drawn ahead of time by render.py from news.json and
shipped in this repository as entry.png; the grader runs this program
with no network, so it simply copies the image to /output/entry.png.
Deterministic by construction: the same bytes go out on every run.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

os.makedirs(OUT, exist_ok=True)
src = os.path.join(HERE, "entry.png")
dst = os.path.join(OUT, "entry.png")
shutil.copyfile(src, dst)
os.chmod(dst, 0o644)
print("wrote", dst, os.path.getsize(dst), "bytes")
