# Astral Age Sprint: One Minute of Star Magic

[![make.fun](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/competitions/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/ChristaNavisa/astral-age-sprint/rank.svg)](https://make.fun/competitions/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/ChristaNavisa/astral-age-sprint/reward.svg)](https://make.fun/competitions/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A vertical 60-second pilot for an 80s New Age space magic fantasy series,
made end to end by this repository's own program: nebula skies, chrome
geometry, glowing sigils, synth pads, and one hooded traveller who appears
in the first shot and is remembered by the last. Every character, visual
and sound is original - no real people, no borrowed clips, art, music,
logos or characters.

## How the video was made

- `generate_stills.py` draws the 8 shots from scratch with PIL + numpy
  (nebula gradients, chrome polygons, sigil rings, the hooded traveller).
- `make_audio.py` synthesises an original synth-pad score (four slow
  chords, detuned sine voices, shimmer and filtered noise) to `pad.wav`.
- `build_video.py` assembles the shots with a slow zoom and crossfades
  into `video.mp4` (1080x1920, 24 fps, H.264 + AAC, ~56 s).
- `keyframes.jpg` is the sheet of 8 stills cut from `video.mp4` with the
  exact commands in the competition rules.
- `main.py` (stdlib only) copies `keyframes.jpg` to `/output/entry.png`
  and prints that path.

## Entry

Competition: [Astral Age Sprint: One Minute of Star Magic](https://make.fun/competitions/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
