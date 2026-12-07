#!/usr/bin/env python3
"""Astral Age Sprint — video generator.

Assembles video.mp4 (1080x1920, H.264 + AAC, ~60 s) from the eight
original scene stills in scenes/shot-N.jpg, with a slow Ken Burns
zoom/pan on every shot and a 0.8 s crossfade between shots, plus an
original ambient synth-pad soundtrack synthesized with numpy.

Run:  python3 generate_video.py
Needs: ffmpeg on PATH, numpy. No network, no secrets.
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(HERE, "scenes")
OUT_VIDEO = os.path.join(HERE, "video.mp4")
OUT_AUDIO = os.path.join(HERE, "audio.wav")

FPS = 30
SHOT_DUR = 8.2          # seconds per shot (before crossfade overlap)
FADE = 0.8              # crossfade seconds between shots
N_SHOTS = 8
W, H = 1080, 1920
SR = 44100

# Per-shot Ken Burns moves: (zoom start, zoom end, x-drift px, y-drift px).
# The source is scaled to 1296x2304; zoompan crops a 1080x1920 window
# (zoom 1.2 == full frame) and drifts it slowly across the shot.
MOVES = [
    (1.00, 1.20, 0, 0),      # 1 opening: slow zoom in, centred
    (1.20, 1.00, -60, 20),   # 2 monoliths: zoom out, drift left
    (1.00, 1.20, 50, -30),   # 3 sigil circle: zoom in, drift right
    (1.20, 1.00, 0, 30),     # 4 valley: zoom out, drift down
    (1.00, 1.20, -40, 0),    # 5 crystals: zoom in, drift left
    (1.20, 1.00, 40, -20),   # 6 ritual: zoom out, drift right
    (1.00, 1.20, 0, -40),    # 7 ascent: zoom in, drift up
    (1.20, 1.00, 0, 0),      # 8 closing: gentle zoom out
]


def build_video_filter():
    """Return (filter_complex string, final video label)."""
    parts = []
    labels = []
    frames = int(SHOT_DUR * FPS)
    for i in range(N_SHOTS):
        z0, z1, dx, dy = MOVES[i]
        z_expr = f"{z0}+({z1}-{z0})*on/{frames - 1}"
        x_expr = f"iw/2-(iw/zoom/2)+{dx}*on/{frames - 1}"
        y_expr = f"ih/2-(ih/zoom/2)+{dy}*on/{frames - 1}"
        parts.append(
            f"[{i}:v]scale=1296:2304,"
            f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}'"
            f":d={frames}:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p[v{i}]"
        )
        labels.append(f"v{i}")

    # Chain crossfades: after fade k the running duration is
    # (k+1)*SHOT_DUR - k*FADE, so fade k+1 starts at k*(SHOT_DUR-FADE).
    cur = labels[0]
    for k in range(1, N_SHOTS):
        offset = k * (SHOT_DUR - FADE)
        nxt = f"xf{k}"
        parts.append(
            f"[{cur}][{labels[k]}]xfade=transition=fade:duration={FADE}"
            f":offset={offset:.3f}[{nxt}]"
        )
        cur = nxt
    return ";".join(parts), cur


def synth_audio():
    """Synthesize 60 s of original ambient synth-pad audio to audio.wav."""
    total = int(60.5 * SR)
    t = np.arange(total, dtype=np.float64) / SR

    # Chord progression, one chord per 15 s: Cmaj9 -> Am9 -> Fmaj7 -> Gadd9.
    chords = [
        [130.81, 164.81, 196.00, 246.94, 293.66],
        [110.00, 130.81, 164.81, 196.00, 246.94],
        [87.31, 110.00, 130.81, 164.81, 196.00],
        [98.00, 123.47, 146.83, 196.00, 220.00],
    ]
    pad = np.zeros(total)
    for ci, freqs in enumerate(chords):
        start = int(ci * 15 * SR)
        end = min(total, int((ci + 1) * 15 * SR) + int(2 * SR))
        seg = np.arange(end - start, dtype=np.float64) / SR
        env = np.minimum(1.0, seg / 3.0) * np.minimum(
            1.0, np.maximum(0.0, (end - start) / SR - seg) / 3.0
        )
        chord = np.zeros(end - start)
        for f in freqs:
            for detune in (-0.003, 0.0, 0.003):
                ff = f * (1.0 + detune)
                chord += (
                    np.sin(2 * np.pi * ff * seg)
                    + 0.4 * np.sin(2 * np.pi * 2 * ff * seg)
                    + 0.15 * np.sin(2 * np.pi * 3 * ff * seg)
                )
        chord *= 0.10 * env
        # Gentle slow shimmer: a 0.08 Hz swell on the whole chord.
        chord *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.08 * seg + ci)
        pad[start:end] += chord

    # Sparse pentatonic shimmer arpeggio, one soft pluck every 0.75 s.
    penta = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50]
    rng = np.random.default_rng(1987)
    pluck_times = np.arange(1.0, 60.0, 0.75)
    arp = np.zeros(total)
    for pt in pluck_times:
        f = float(rng.choice(penta))
        s0 = int(pt * SR)
        length = int(1.8 * SR)
        s1 = min(total, s0 + length)
        seg = np.arange(s1 - s0, dtype=np.float64) / SR
        note = (np.sin(2 * np.pi * f * seg)
                + 0.3 * np.sin(2 * np.pi * 2 * f * seg))
        note *= np.exp(-seg * 2.2) * 0.12
        arp[s0:s1] += note

    mix = pad + arp
    # Master fade in/out and normalise to -3 dBFS peak.
    fade = np.minimum(1.0, t / 2.0) * np.minimum(
        1.0, np.maximum(0.0, 60.0 - t) / 2.0
    )
    mix *= fade
    peak = np.max(np.abs(mix))
    if peak > 0:
        mix *= 0.7 / peak
    stereo = np.column_stack([mix, mix])
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(OUT_AUDIO, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"wrote {OUT_AUDIO} ({os.path.getsize(OUT_AUDIO)} bytes)")


def main():
    for i in range(1, N_SHOTS + 1):
        path = os.path.join(SCENES, f"shot-{i}.jpg")
        if not os.path.exists(path):
            sys.exit(f"missing scene image: {path}")

    synth_audio()

    filt, last = build_video_filter()
    total_dur = N_SHOTS * SHOT_DUR - (N_SHOTS - 1) * FADE
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for i in range(N_SHOTS):
        # Single still per input: zoompan expands it to SHOT_DUR seconds.
        cmd += ["-i", os.path.join(SCENES, f"shot-{i + 1}.jpg")]
    cmd += ["-i", OUT_AUDIO,
            "-filter_complex", filt,
            "-map", f"[{last}]", "-map", f"{N_SHOTS}:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "160k",
            "-t", f"{total_dur:.3f}",
            OUT_VIDEO]
    print("running ffmpeg ...")
    subprocess.run(cmd, check=True)
    size = os.path.getsize(OUT_VIDEO)
    print(f"wrote {OUT_VIDEO} ({size} bytes, {size / 1048576:.1f} MiB)")


if __name__ == "__main__":
    main()
