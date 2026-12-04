#!/usr/bin/env python3
"""news-image-20261203 entrypoint: place the rendered newspaper at /output/entry.png.

The newspaper itself is drawn in code by render.py (Python PIL, no network,
no AI image generation) and stored as entry.png in this repo. This program
only copies it to the output path the harness reads.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    os.makedirs("/output", exist_ok=True)
    dst = "/output/entry.png"
    shutil.copyfile(src, dst)
    print("wrote", dst, os.path.getsize(dst), "bytes")


if __name__ == "__main__":
    main()
