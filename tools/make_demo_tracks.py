"""Generate the royalty-free demo loops in music/.

These are synthesized from scratch (clave, cowbell, bass tumbao, piano montuno)
so the example station has something legal to play out of the box.
Replace them with real, licensed music before going on air.

Usage: python3 tools/make_demo_tracks.py   (needs numpy and ffmpeg)
"""
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "music")

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7,
        "G#": 8, "A": 9, "A#": 10, "B": 11}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] - 9) / 12 + (octave - 4))


def env(n, attack=0.004, decay=6.0):
    t = np.arange(n) / SR
    return np.minimum(t / attack, 1.0) * np.exp(-decay * t)


def piano(freq, dur):
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * freq * k * t) / k ** 1.6 for k in range(1, 6))
    return s * env(n, decay=5.0) * 0.22


def bass(freq, dur):
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t)
    return s * env(n, attack=0.008, decay=3.5) * 0.55


def clave():
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2500 * t) * env(n, attack=0.001, decay=55) * 0.5


def cowbell(accent):
    n = int(SR * 0.16)
    t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 562 * t)) + np.sign(np.sin(2 * np.pi * 845 * t))
    return s * env(n, attack=0.001, decay=22) * (0.16 if accent else 0.09)


def shaker(accent, rng):
    n = int(SR * 0.05)
    s = rng.standard_normal(n)
    s = np.diff(s, prepend=0)  # crude high-pass
    return s * env(n, attack=0.002, decay=70) * (0.10 if accent else 0.05)


def conga(freq, rng):
    n = int(SR * 0.22)
    t = np.arange(n) / SR
    sweep = freq * (1 + 0.25 * np.exp(-40 * t))
    s = np.sin(2 * np.pi * np.cumsum(sweep) / SR) + 0.1 * rng.standard_normal(n) * np.exp(-90 * t)
    return s * env(n, attack=0.002, decay=16) * 0.35


def add(buf, pos, sig):
    end = min(len(buf), pos + len(sig))
    if pos < len(buf):
        buf[pos:end] += sig[: end - pos]


def render(bpm, chords, bars, seed):
    """chords: list of (root, third, fifth) note names, one chord per bar."""
    rng = np.random.default_rng(seed)
    step = 60.0 / bpm / 2  # one eighth note
    total = int(SR * (bars * 8 * step + 1.5))
    buf = np.zeros(total)
    for bar in range(bars):
        root, third, fifth = chords[bar % len(chords)]
        nxt = chords[(bar + 1) % len(chords)][0]
        for s in range(8):
            pos = int(SR * (bar * 8 + s) * step)
            # son clave 3-2 across two bars
            if (bar % 2 == 0 and s in (0, 3, 6)) or (bar % 2 == 1 and s in (2, 4)):
                add(buf, pos, clave())
            if s % 2 == 0:
                add(buf, pos, cowbell(accent=s in (0, 4)))
            add(buf, pos, shaker(accent=s % 2 == 0, rng=rng))
            # conga tumbao: slaps and open tones
            if s in (3, 7):
                add(buf, pos, conga(190, rng))
            if s == 6:
                add(buf, pos, conga(150, rng))
            # bass tumbao: "and of 2" plays the fifth, beat 4 anticipates next root
            if s == 3:
                add(buf, pos, bass(hz(fifth, 2), step * 2.5))
            if s == 6:
                add(buf, pos, bass(hz(nxt, 2), step * 4))
            # piano montuno in octaves
            pattern = {0: root, 1: third, 3: fifth, 4: third, 6: root, 7: fifth}
            if bar >= 2 and s in pattern:
                for octv in (4, 5):
                    add(buf, pos, piano(hz(pattern[s], octv), step * 1.6))
    # fade in / out, normalize
    fade = int(SR * 1.2)
    buf[-fade:] *= np.linspace(1, 0, fade)
    buf /= np.max(np.abs(buf)) * 1.12
    return buf


TRACKS = [
    ("01-demo-la-menor", "Demo 1 - Montuno en La menor", 184,
     [("A", "C", "E"), ("D", "F", "A"), ("E", "G#", "B"), ("D", "F", "A")], 24, 1),
    ("02-demo-do-mayor", "Demo 2 - Tumbao en Do", 172,
     [("C", "E", "G"), ("F", "A", "C"), ("G", "B", "D"), ("F", "A", "C")], 24, 2),
    ("03-demo-re-menor", "Demo 3 - Descarga en Re menor", 196,
     [("D", "F", "A"), ("G", "A#", "D"), ("A", "C#", "E"), ("A", "C#", "E")], 28, 3),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for slug, title, bpm, chords, bars, seed in TRACKS:
        audio = render(bpm, chords, bars, seed)
        pcm = (audio * 32767).astype("<i2")
        stereo = np.column_stack([pcm, pcm]).tobytes()
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            with wave.open(tmp, "wb") as w:
                w.setnchannels(2)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes(stereo)
        dest = os.path.join(OUT, slug + ".mp3")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name,
             "-codec:a", "libmp3lame", "-b:a", "128k",
             "-metadata", "title=" + title,
             "-metadata", "artist=Hijos de Cali (demo)",
             dest],
            check=True,
        )
        os.unlink(tmp.name)
        print("wrote", dest)


if __name__ == "__main__":
    sys.exit(main())
