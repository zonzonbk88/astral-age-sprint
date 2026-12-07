[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/zonzonbk88/astral-age-sprint/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/zonzonbk88/astral-age-sprint/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

# Astral Age Sprint: One Minute of Star Magic

A 60-second vertical pilot for an 80s New Age space-magic fantasy
series. A hooded traveller in a violet cloak, marked with a glowing
amber sigil, crosses a nebula world of chrome monoliths, crystal
spires and floating runes, and climbs a stairway of light through a
star gate.

Everything is original: the eight scene stills were generated for this
entry in a 1980s airbrushed paperback-cover style, and the ambient
synth-pad soundtrack was synthesized from scratch (see
`generate_video.py`).

## Files

- `video.mp4` — the finished video: 1080x1920, H.264 + AAC, 60 s.
- `keyframes.jpg` — the sheet of 8 stills the judge sees, made from
  `video.mp4` with the exact ffmpeg commands in the kit's RULES.txt.
- `generate_video.py` — builds `video.mp4` from `scenes/shot-N.jpg`
  (slow Ken Burns zoom/pan per shot, 0.8 s crossfades) and synthesizes
  the soundtrack. Run it with `python3 generate_video.py`; it needs
  ffmpeg on PATH and numpy, no network, no secrets.
- `scenes/shot-1.jpg` … `scenes/shot-8.jpg` — the eight original
  scene stills, one per ~7.5 s shot.
- `main.py` — the entrypoint: copies `keyframes.jpg` to
  `/output/entry.png` and prints the path (stdlib only).

## Shots

1. The traveller before a huge glowing nebula gate.
2. Chrome monoliths and floating rings under a starfield.
3. A glowing sigil circle / star map, hand raised.
4. A luminous path through a nebula valley.
5. Crystal spires with chrome reflections.
6. A ritual among floating golden runes.
7. Ascending a stairway of light toward the portal.
8. Walking into the light, looking back — the gate remembered.
