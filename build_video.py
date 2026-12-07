#!/usr/bin/env python3
"""Assemble video.mp4 from the 8 stills: a slow zoom on each shot,
0.6 s crossfades between shots, original synth pad underneath.
1080x1920, 24 fps, H.264 + AAC, ~55.8 s."""
import subprocess
import sys

SEG = 7.5
FADE = 0.6
FPS = 24

inputs = []
filters = []
for i in range(8):
    inputs += ["-loop", "1", "-t", str(SEG), "-i", f"still-{i}.png"]
    filters.append(
        f"[{i}:v]zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':"
        f"y='ih/2-(ih/zoom/2)':d=180:s=1080x1920:fps={FPS},"
        f"format=yuv420p[v{i}]"
    )

chain = "[v0][v1]xfade=transition=fade:duration=0.6:offset=6.9[x1]"
off = 6.9
for k in range(2, 8):
    off += SEG - FADE
    chain += f";[x{k-1}][v{k}]xfade=transition=fade:duration=0.6:offset={off:.1f}[x{k}]"
filters.append(chain)

fc = ";".join(filters)
cmd = (["ffmpeg", "-y"] + inputs +
       ["-i", "pad.wav", "-filter_complex", fc,
        "-map", "[x7]", "-map", "8:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart",
        "video.mp4"])
print(" ".join(cmd))
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stdout[-2000:])
print(r.stderr[-3000:])
sys.exit(r.returncode)
