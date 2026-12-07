"""Astral Age Sprint entrypoint (stdlib only).

The video was made before entry by the repository's own program
(generate_stills.py + make_audio.py + build_video.py) and its sheet of
8 stills (keyframes.jpg) was cut from it with the exact commands in
RULES.txt. This program only hands that sheet in.
"""
import os
import shutil

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, "entry.png")
shutil.copyfile(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "keyframes.jpg"),
    out,
)
print(out)
