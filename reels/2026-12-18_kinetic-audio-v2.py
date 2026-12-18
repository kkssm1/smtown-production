#!/usr/bin/env python3
"""RESCENE / FIFTY FIFTY kinetic videos v2 audio.
Original self-synthesized royalty-free music + SFX (no external samples, no copyrighted melodies).
RESCENE: winter sweet-pop (music box / pluck / soft pop drums), F major, 112 BPM.
FIFTY FIFTY: Christmas pop (piano stabs / sleigh bells / walking bass), C major, 96 BPM.
Scene starts: 0 / 4.8 / 10.2 / 15.6 / 20.8, total 25.0s. SFX synced to scene + headline moments.
"""
import math, os, subprocess, wave, struct
import numpy as np

SR = 48000
DUR = 25.0
N = int(SR * DUR)
rng = np.random.default_rng(20261218)
SCENES = [0.0, 4.8, 10.2, 15.6, 20.8]

def midi(m): return 440.0 * 2 ** ((m - 69) / 12)

class Mix:
    def __init__(self):
        self.buf = np.zeros((N, 2), dtype=np.float64)
    def add(self, sig, t0, gain=1.0, pan=0.0):
        i0 = int(t0 * SR)
        if i0 >= N: return
        sig = np.asarray(sig, dtype=np.float64)
        n = min(len(sig), N - i0)
        if n <= 0: return
        l = gain * math.cos((pan + 1) * math.pi / 4)
        r = gain * math.sin((pan + 1) * math.pi / 4)
        self.buf[i0:i0+n, 0] += sig[:n] * l
        self.buf[i0:i0+n, 1] += sig[:n] * r
    def save(self, path):
        # gentle master: fade in/out, soft clip, peak normalize to -1 dBFS (loudnorm done in ffmpeg)
        t = np.arange(N) / SR
        env = np.minimum(1, t / 0.15) * np.minimum(1, (DUR - t) / 1.2)
        x = self.buf * env[:, None]
        x = np.tanh(x * 1.1) / np.tanh(1.1)
        peak = np.max(np.abs(x)) or 1
        x = x / peak * 0.89
        pcm = (x * 32767).astype(np.int16)
        with wave.open(path, "wb") as wf:
            wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())

def tone(freq, dur, kind="pluck", vol=1.0):
    t = np.arange(int(SR * dur)) / SR
    if kind == "musicbox":   # bright bell, fast decay
        s = (np.sin(2*np.pi*freq*t) + 0.45*np.sin(2*np.pi*freq*3*t) + 0.18*np.sin(2*np.pi*freq*5.4*t))
        env = np.exp(-t * 6.0) * np.minimum(1, t / 0.004)
    elif kind == "pluck":
        s = (np.sin(2*np.pi*freq*t) + 0.35*np.sin(2*np.pi*freq*2*t) + 0.12*np.sin(2*np.pi*freq*3*t))
        env = np.exp(-t * 7.5) * np.minimum(1, t / 0.005)
    elif kind == "piano":    # warmer, longer
        s = (np.sin(2*np.pi*freq*t) + 0.5*np.sin(2*np.pi*freq*2*t) + 0.22*np.sin(2*np.pi*freq*3*t) + 0.08*np.sin(2*np.pi*freq*4.2*t))
        env = np.exp(-t * 2.6) * np.minimum(1, t / 0.006)
    elif kind == "bass":
        s = np.sin(2*np.pi*freq*t) + 0.25*np.sin(2*np.pi*freq*2*t)
        env = np.exp(-t * 3.2) * np.minimum(1, t / 0.01)
    elif kind == "pad":
        s = np.sin(2*np.pi*freq*t) + 0.4*np.sin(2*np.pi*freq*1.005*t) + 0.3*np.sin(2*np.pi*freq*2*t)
        env = np.minimum(1, t / 0.35) * np.minimum(1, (dur - t) / 0.35)
    else:
        s = np.sin(2*np.pi*freq*t); env = np.exp(-t * 4)
    return s * env * vol

def kick(vol=1.0):
    t = np.arange(int(SR*0.28)) / SR
    f = 130 * np.exp(-t * 14) + 46
    ph = np.cumsum(2*np.pi*f) / SR
    return np.sin(ph) * np.exp(-t*11) * vol

def noise_burst(dur, hp=0.0, vol=1.0, decay=30):
    n = int(SR*dur); x = rng.standard_normal(n)
    if hp:  # crude high-pass by differencing blend
        x = np.concatenate([[0], np.diff(x)]) * 0.7 + x * (1-hp)
    t = np.arange(n)/SR
    return x * np.exp(-t*decay) * np.minimum(1, t/0.003) * vol

def clap(vol=1.0):
    out = np.zeros(int(SR*0.25))
    for dt in (0, 0.012, 0.024, 0.05):
        b = noise_burst(0.2, hp=0.75, vol=vol, decay=26 if dt < 0.05 else 16)
        i = int(dt*SR); out[i:i+len(b)] += b[:len(out)-i]
    return out

def shaker(vol=1.0):
    return noise_burst(0.09, hp=0.9, vol=vol, decay=55)

def sleigh(vol=1.0):
    # metallic jingle: high partials + bright noise
    t = np.arange(int(SR*0.22))/SR
    s = sum(np.sin(2*np.pi*f*t + p) for f, p in [(6200,0),(8450,1.3),(11200,2.1),(13900,0.7)]) / 4
    return (s * np.exp(-t*22) + noise_burst(0.22, hp=0.92, vol=0.5, decay=30)) * vol

# ---------- SFX ----------
def sfx_pop(mix, t, vol=0.5, pan=0):
    tt = np.arange(int(SR*0.16))/SR
    f = 620*np.exp(-tt*16)+240
    mix.add(np.sin(np.cumsum(2*np.pi*f)/SR)*np.exp(-tt*24), t, vol, pan)

def sfx_whoosh(mix, t, vol=0.32):
    n = int(SR*0.55); x = rng.standard_normal(n)
    # moving-average lowpass with opening cutoff -> rising whoosh
    y = np.zeros(n); a = 0.0
    for i in range(n):
        k = 0.02 + 0.30 * (i/n)**2
        a += k*(x[i]-a); y[i] = a
    env = np.sin(np.pi*np.arange(n)/n)**1.5
    mix.add(y*env*3.2, t, vol, -0.15); mix.add(y*env*3.2, t+0.03, vol*0.8, 0.15)

def sfx_sparkle(mix, t, base=88, vol=0.34):
    for i, m in enumerate([0, 4, 7, 12, 16]):
        mix.add(tone(midi(base+m), 0.7, "musicbox"), t + i*0.07, vol, pan=-0.4+0.2*i)

def sfx_chime(mix, t, notes=(76, 79, 84), vol=0.4):
    for i, m in enumerate(notes):
        mix.add(tone(midi(m), 1.4, "musicbox"), t + i*0.13, vol, pan=-0.25+0.25*i)

def sfx_shutter(mix, t, vol=0.5):
    mix.add(noise_burst(0.05, hp=0.8, vol=1, decay=90), t, vol, -0.2)
    mix.add(noise_burst(0.07, hp=0.7, vol=0.9, decay=70), t+0.09, vol, 0.2)

def sfx_tick(mix, t, vol=0.30):
    mix.add(tone(2100, 0.05, "sine"), t, vol, 0.25)

def sfx_click(mix, t, vol=0.34):
    mix.add(noise_burst(0.04, hp=0.85, vol=1, decay=110), t, vol, 0)

# ---------- RESCENE: winter sweet-pop, F major, 112 BPM ----------
def build_rescene():
    mix = Mix(); bpm = 112; beat = 60/bpm; bar = beat*4
    # F  C  Dm  Bb  (midi roots F3=53)
    chords = [(53, [65,69,72]), (48, [64,67,72]), (50, [62,65,69]), (46, [62,65,70])]
    melody = [77,76,74,72, 74,76,77,79, 81,79,77,76, 74,72,74,76]  # original, per 8th-ish steps over 2 bars
    nbars = int(DUR/bar)+1
    for b in range(nbars):
        t0 = b*bar; root, tri = chords[b % 4]
        for m in tri: mix.add(tone(midi(m-12), bar, "pad"), t0, 0.055)
        # bass 8ths (root / fifth bounce)
        for s in range(8):
            mix.add(tone(midi(root + (7 if s % 4 == 2 else 0)), 0.3, "bass"), t0+s*beat/2, 0.30)
        # pluck arpeggio 16ths light, alternating pan
        arp = [tri[0]+12, tri[1]+12, tri[2]+12, tri[1]+12]
        for s in range(16):
            if b == 0 and s < 4: continue
            mix.add(tone(midi(arp[s % 4]), 0.35, "pluck"), t0+s*beat/4, 0.10, pan=-0.35 if s % 2 else 0.35)
        # music-box melody, 8 notes/bar, rests on some steps
        for s in range(8):
            m = melody[(b*8+s) % len(melody)]
            if (b*8+s) % 8 in (3, 6): continue
            mix.add(tone(midi(m), 0.8, "musicbox"), t0+s*beat/2, 0.20)
        # drums: soft kick 1&3(+and of 3 late bars), clap 2&4, shaker 8ths
        for bt in (0, 2):
            mix.add(kick(), t0+bt*beat, 0.55)
        if b >= 4: mix.add(kick(), t0+3.5*beat, 0.32)
        for bt in (1, 3):
            mix.add(clap(), t0+bt*beat, 0.20)
        for s in range(8):
            mix.add(shaker(), t0+s*beat/2, 0.055 if s % 2 == 0 else 0.035, pan=0.3)
    # SFX sync: whoosh into scenes, pop on headline, shutter on photocards, sparkle on 10+, chime CTA
    for i, s in enumerate(SCENES):
        if i: sfx_whoosh(mix, s-0.28, 0.26)
        sfx_pop(mix, s+0.32, 0.42)
    sfx_sparkle(mix, 4.8+0.55, base=89, vol=0.36)     # 10+ key number
    sfx_shutter(mix, 4.8+1.7, 0.42)                    # photocard rows
    sfx_shutter(mix, 4.8+2.6, 0.34)
    sfx_click(mix, 10.2+0.9); sfx_click(mix, 10.2+2.4)  # schedule slots
    sfx_sparkle(mix, 15.6+0.8, base=84, vol=0.28)      # offline spots
    sfx_chime(mix, 20.8+0.45, notes=(77, 81, 84, 89), vol=0.38)  # SAVE THE DATES
    return mix

# ---------- FIFTY FIFTY: Christmas pop, C major, 96 BPM ----------
def build_fifty():
    mix = Mix(); bpm = 96; beat = 60/bpm; bar = beat*4
    # C  Am  F  G
    chords = [(48, [60,64,67]), (45, [57,60,64]), (41, [57,60,65]), (43, [59,62,67])]
    melody = [72,74,76,79, 76,74,72,74, 76,79,81,79, 76,74,72,71]
    nbars = int(DUR/bar)+1
    for b in range(nbars):
        t0 = b*bar; root, tri = chords[b % 4]
        for m in tri: mix.add(tone(midi(m-12), bar, "pad"), t0, 0.05)
        # piano chord stabs on 1, 2.5, 4 (syncopated holiday pop)
        for bt, v in [(0, 0.20), (1.5, 0.14), (3, 0.17)]:
            for m in tri: mix.add(tone(midi(m), 0.9, "piano"), t0+bt*beat, v)
        # walking bass quarters root-3-5-approach
        walk = [root, root+4, root+7, root+11]
        for bt in range(4):
            mix.add(tone(midi(walk[bt]), 0.45, "bass"), t0+bt*beat, 0.32)
        # glockenspiel melody (musicbox timbre), quarters + pickup
        for s in range(4):
            m = melody[(b*4+s) % len(melody)]
            mix.add(tone(midi(m+12), 0.9, "musicbox"), t0+s*beat, 0.13)
        mix.add(tone(midi(melody[(b*4+3) % len(melody)]+12), 0.6, "musicbox"), t0+3.5*beat, 0.09, pan=0.3)
        # drums + sleigh bells 8ths (accent on beats)
        for bt in (0, 2): mix.add(kick(), t0+bt*beat, 0.50)
        for bt in (1, 3): mix.add(clap(), t0+bt*beat, 0.17)
        for s in range(8):
            mix.add(sleigh(), t0+s*beat/2, 0.16 if s % 2 == 0 else 0.10, pan=-0.3 if s % 2 else 0.3)
    # SFX sync: jingle whoosh transitions, pop headline, sparkle on 30, clock ticks deadline, chime CTA
    for i, s in enumerate(SCENES):
        if i:
            sfx_whoosh(mix, s-0.28, 0.22)
            mix.add(sleigh(), s-0.05, 0.30, pan=0)
        sfx_pop(mix, s+0.32, 0.40)
    sfx_sparkle(mix, 4.8+0.55, base=84, vol=0.34)      # 30 winners
    for i in range(4): sfx_tick(mix, 10.2+0.8+i*0.5, 0.26)  # deadline checklist ticks
    sfx_chime(mix, 15.6+0.8, notes=(72, 76, 79), vol=0.30)  # Taipei/next
    sfx_chime(mix, 20.8+0.45, notes=(72, 76, 79, 84), vol=0.38)  # BEFORE DEC 19
    mix.add(sleigh(), 20.8+1.1, 0.26)
    return mix

def mux(key, mix, outdir, srcdir):
    wav = os.path.join(outdir, f"{key}_music_sfx.wav")
    mix.save(wav)
    src = os.path.join(srcdir, f"kinetic_{key}.mp4")
    dst = os.path.join(outdir, f"kinetic_{key}_audio_v2.mp4")
    # video stream copy (visuals unchanged) + loudnorm to -14 LUFS / -1 dBTP
    cmd = ["ffmpeg", "-y", "-i", src, "-i", wav,
           "-map", "0:v", "-map", "1:a", "-c:v", "copy",
           "-af", "loudnorm=I=-14:TP=-1:LRA=7",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", "25", dst]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-2000:])
    print(key, dst, os.path.getsize(dst))

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(os.path.dirname(here), "2026-12-17-html-kinetic-rescene-fifty")
    mux("rescene", build_rescene(), here, src)
    mux("fifty", build_fifty(), here, src)
