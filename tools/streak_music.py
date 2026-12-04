"""Builds the streak music clips in audio/streak/ (about 5-6 seconds each).

Vivaldi and Bach: famous openings written out from the public-domain scores and played by simple
synthesised instruments, so no recording rights are involved.
Rock and pop: ORIGINAL short instrumentals in those styles (not copies of any real song, which
would need a licence). Run:  python3 tools/streak_music.py   (needs numpy and ffmpeg)
"""
import numpy as np, subprocess, os, wave

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), '..', 'audio', 'streak')
rng = np.random.default_rng(7)
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(n):
    """'C#5' -> 73"""
    p = NAMES[n[0]]
    i = 1
    while i < len(n) and n[i] in '#b':
        p += 1 if n[i] == '#' else -1
        i += 1
    return p + 12 * (int(n[i:]) + 1)


def hz(n):
    return 440 * 2 ** ((midi(n) - 69) / 12) if isinstance(n, str) else n


def env(n, a=0.01, d=0.0, r=0.03, decay=0.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    if decay:
        e = e * np.exp(-t * decay)
    rr = int(SR * r)
    if rr and n > rr:
        e[-rr:] *= np.linspace(1, 0, rr)
    return e


def additive(f, dur, harm, vib=0.0, vibrate=5.5, detune=0.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    ph = 2 * np.pi * f * t
    if vib:
        ph = ph + (vib * f / vibrate) * np.sin(2 * np.pi * vibrate * t) * (t > 0.1)
    w = np.zeros(n)
    for k, amp in harm:
        w += amp * np.sin(k * ph * (1 + detune * k))
    return w


def lowpass(x, cutoff):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (fr / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def highpass(x, cutoff):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 - 1 / np.sqrt(1 + (fr / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


# ---- instruments: each returns a mono array for one note ----
SAW = [(k, 0.9 ** k / k) for k in range(1, 14)]


def strings(f, d):
    return additive(f, d, SAW, vib=0.005) * env(int(SR * d), a=0.04, r=0.06)


def violin(f, d):
    return additive(f, d, SAW, vib=0.007) * env(int(SR * d), a=0.025, r=0.04)


def pizz(f, d):
    return additive(f, d, [(1, 1), (2, .5), (3, .25)]) * env(int(SR * d), a=0.003, decay=9)


def organ(f, d):
    return additive(f, d, [(0.5, .5), (1, 1), (2, .7), (3, .35), (4, .3), (6, .15), (8, .2)]) * env(int(SR * d), a=0.02, r=0.08)


def harpsi(f, d):
    return additive(f, d, [(k, 1 / k ** 0.7) for k in range(1, 16)]) * env(int(SR * d), a=0.002, decay=3.5, r=0.02)


def piano(f, d):
    h = [(k * (1 + 0.0004 * k * k), 1 / k ** 1.4) for k in range(1, 9)]
    return additive(f, d, h) * env(int(SR * d), a=0.003, decay=2.2, r=0.05)


def flute(f, d):
    n = int(SR * d)
    w = additive(f, d, [(1, 1), (2, .25), (3, .08)], vib=0.006)
    return (w + 0.03 * rng.standard_normal(n)) * env(n, a=0.03, r=0.04)


def guitar(f, d):  # distorted power chord: root + fifth + octave
    w = sum(additive(f * m, d, SAW, detune=0.0005) for m in (1, 1.4983, 2))
    w = np.tanh(4 * w)
    return lowpass(w, 3200) * env(int(SR * d), a=0.005, r=0.05)


def mute(f, d):  # palm-muted chug
    w = np.tanh(5 * sum(additive(f * m, d, SAW) for m in (1, 1.4983)))
    return lowpass(w, 1400) * env(int(SR * d), a=0.003, decay=14, r=0.01)


def bass(f, d):
    return lowpass(additive(f, d, SAW), 900) * env(int(SR * d), a=0.005, r=0.03)


def pluck(f, d):
    sq = [(k, 1 / k) for k in range(1, 16, 2)]
    return lowpass(additive(f, d, sq), 4000) * env(int(SR * d), a=0.002, decay=7, r=0.02)


def pad(f, d):
    w = additive(f, d, SAW, detune=0.0) + additive(f * 1.004, d, SAW) + additive(f * 0.996, d, SAW)
    return lowpass(w / 3, 2200) * env(int(SR * d), a=0.25, r=0.25)


def marimba(f, d):
    return additive(f, d, [(1, 1), (4, .25), (10, .05)]) * env(int(SR * d), a=0.002, decay=6)


def lead(f, d):
    return lowpass(additive(f, d, SAW, vib=0.004, vibrate=6), 3000) * env(int(SR * d), a=0.01, r=0.05)


def uke(f, d):
    return additive(f, d, [(k, 1 / k ** 1.2) for k in range(1, 10)]) * env(int(SR * d), a=0.003, decay=5)


# ---- drums ----
def kick(d=0.35):
    n = int(SR * d); t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def snare(d=0.25):
    n = int(SR * d); t = np.arange(n) / SR
    return (highpass(rng.standard_normal(n), 1500) * 0.7 + np.sin(2 * np.pi * 190 * t) * 0.5) * np.exp(-t * 18)


def hat(d=0.06):
    n = int(SR * d); t = np.arange(n) / SR
    return highpass(rng.standard_normal(n), 7000) * np.exp(-t * 60) * 0.5


def clap(d=0.2):
    n = int(SR * d); t = np.arange(n) / SR
    e = np.exp(-t * 25) + 0.6 * np.exp(-((t - 0.012) % 0.011) * 300) * (t < 0.035)
    return highpass(rng.standard_normal(n), 1200) * e * 0.8


def crash(d=1.6):
    n = int(SR * d); t = np.arange(n) / SR
    return highpass(rng.standard_normal(n), 4000) * np.exp(-t * 2.5) * 0.45


DRUM = {'k': kick, 's': snare, 'h': hat, 'c': clap, 'x': crash}


class Song:
    def __init__(self, bpm, length=6.0):
        self.b = 60 / bpm
        self.x = np.zeros(int(SR * (length + 2)))
        self.length = length

    def note(self, inst, beat, dur, n, vol=0.3):
        start = int(SR * beat * self.b)
        if start >= len(self.x):
            return
        w = inst(hz(n), dur * self.b) * vol
        w = w[:len(self.x) - start]
        self.x[start:start + len(w)] += w

    def line(self, inst, beat, seq, vol=0.3, legato=0.95):
        """seq: list of (note or None, beats)"""
        for n, d in seq:
            if n:
                for nn in (n if isinstance(n, (list, tuple)) else [n]):
                    self.note(inst, beat, d * legato, nn, vol)
            beat += d
        return beat

    def drums(self, beat, pattern, step=0.5, vol=0.5, bars=1):
        """pattern: string per step, letters from DRUM; '.' = rest; several letters per step joined by '+'"""
        steps = pattern.split()
        for _ in range(bars):
            for s in steps:
                for ch in s.split('+'):
                    if ch in DRUM:
                        w = DRUM[ch]() * vol
                        st = int(SR * beat * self.b)
                        w = w[:max(0, len(self.x) - st)]
                        self.x[st:st + len(w)] += w
                beat += step
        return beat

    def save(self, name, reverb=0.25):
        x = self.x
        for dly, g in [(0.029, 1), (0.037, .85), (0.041, .7), (0.053, .55), (0.067, .4), (0.089, .3)]:
            k = int(SR * dly)
            r = np.zeros_like(x); r[k:] = x[:-k] * g * reverb; x = x + r
        x = x[:int(SR * self.length)]
        f = int(SR * 0.45); x[-f:] *= np.linspace(1, 0, f)
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.88
        os.makedirs(OUT, exist_ok=True)
        tmp = os.path.join(OUT, name + '.wav')
        with wave.open(tmp, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((x * 32767).astype(np.int16).tobytes())
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp, '-c:a', 'aac', '-b:a', '128k', os.path.join(OUT, name + '.m4a')], check=True)
        os.remove(tmp)
        print(name)


# ================= VIVALDI (public-domain scores) =================
def vivaldi():
    # 1. Spring (La Primavera), Allegro, RV 269 - opening theme
    s = Song(158, 5.6)
    b = s.line(violin, 0, [('E5', .5), ('G#5', .5), ('G#5', .5), ('G#5', .5), ('F#5', .25), ('E5', .25), ('B5', 1.5), ('B5', .25), ('A5', .25),
                           ('G#5', .5), ('G#5', .5), ('G#5', .5), ('F#5', .25), ('E5', .25), ('B5', 1.5), ('B5', .25), ('A5', .25),
                           ('G#5', .5), ('A5', .25), ('B5', .25), ('A5', .5), ('G#5', .5), ('F#5', .5), ('D#5', .5), ('B4', 1), ('E5', 2)])
    s.line(strings, 0, [(None, .5), (['E3', 'B3'], 4), (['E3', 'B3'], 4), (['B2', 'F#3'], 4), (['E3', 'G#3', 'B3'], 2)], vol=.18)
    s.save('vivaldi-1')

    # 2. Summer (L'estate), Presto, RV 315 - the storm: tremolo G minor scales racing down
    s = Song(150, 5.6)
    beat = 0
    for top in ['G5', 'G5', 'D6', 'G5']:
        seq = ['G5', 'F#5', 'Eb5', 'D5', 'C5', 'Bb4', 'A4', 'G4'] if top == 'G5' else ['D6', 'C6', 'Bb5', 'A5', 'G5', 'F#5', 'Eb5', 'D5']
        for n in seq:
            for r in range(2):
                s.note(violin, beat, .12, n, .3); beat += .125
    s.line(strings, 0, [('G2', 2), ('G2', 2), ('D3', 2), ('G2', 2), (['G2', 'D3'], 3)], vol=.25)
    s.drums(0, 'k . . . k . . .', step=.5, vol=.25, bars=2)
    s.save('vivaldi-2')

    # 3. Winter (L'inverno), Largo, RV 297 - violin melody over pizzicato
    s = Song(66, 6.0)
    s.line(violin, 0, [('Bb4', .5), ('Eb5', 1), ('D5', .5), ('Eb5', .5), ('F5', 1.5), ('G5', .5), ('Ab5', .5), ('G5', .5), ('F5', .5), ('Eb5', 1)], vol=.35)
    for i, ch in enumerate([['Eb3', 'G3', 'Bb3'], ['Eb3', 'G3', 'Bb3'], ['Bb2', 'F3', 'Ab3'], ['Eb3', 'G3', 'Bb3']]):
        for k in range(4):
            s.line(pizz, i * 2 + k * .5, [(ch, .5)], vol=.18)
    s.save('vivaldi-3')

    # 4. Autumn (L'autunno), Allegro, RV 293 - the peasants' dance
    s = Song(126, 5.6)
    s.line(violin, 0, [('F5', .5), ('F5', .5), ('F5', .5), ('C5', .25), ('A4', .25), ('F5', .5), ('F5', .5), ('F5', .5), ('C5', .25), ('A4', .25),
                       ('F5', .5), ('G5', .5), ('A5', .5), ('G5', .25), ('F5', .25), ('E5', .5), ('C5', .5), ('C5', 1),
                       ('Bb5', .5), ('A5', .5), ('G5', .5), ('F5', .5), ('E5', .5), ('D5', .5), ('C5', 1), ('F5', 2)])
    s.line(strings, 0, [(['F3', 'C4'], 4), (['C3', 'G3'], 4), (['C3', 'Bb3'], 2), (['F3', 'C4'], 3)], vol=.18)
    s.save('vivaldi-4')

    # 5. Gloria, RV 589 - opening: leaping octaves in D major
    s = Song(132, 5.6)
    seq = []
    for n in ['D', 'D', 'A', 'A', 'B', 'G', 'A', 'A']:
        lo = n + ('4' if n in 'DA' else '4')
        seq += [(lo, .25), (n + '5', .25)]
    s.line(violin, 0, seq * 1 + [('F#5', .5), ('G5', .5), ('A5', 1), ('D6', 2)], vol=.3)
    s.line(strings, 0, [(['D3', 'A3', 'F#4'], 2), (['G3', 'B3', 'D4'], 1), (['A3', 'C#4', 'E4'], 1), (['D3', 'A3', 'F#4'], 2), (['A2', 'E3', 'C#4'], 2), (['D3', 'A3', 'F#4'], 2)], vol=.2)
    s.drums(0, 'k . k . k . k .', step=.5, vol=.2, bars=3)
    s.save('vivaldi-5')


# ================= BACH (public-domain scores) =================
def bach():
    # 1. Toccata and Fugue in D minor, BWV 565 - the opening
    s = Song(60, 6.0)
    b = s.line(organ, 0, [('A5', .12), ('G5', .12), ('A5', .9), (None, .3), ('G5', .1), ('F5', .1), ('E5', .1), ('D5', .1), ('C#5', .45), ('D5', .9)], vol=.3)
    b = s.line(organ, b + .4, [('A4', .12), ('G4', .12), ('A4', .9), (None, .3), ('E4', .2), ('F4', .2), ('C#4', .3), ('D4', 1.2)], vol=.3)
    s.line(organ, 0.3, [('A3', .5)], vol=.2)
    s.line(organ, b - 1.2, [(['D2', 'D3'], 1.4)], vol=.35)
    s.save('bach-1')

    # 2. Prelude in C major, BWV 846 (Well-Tempered Clavier I)
    s = Song(76, 6.0)
    beat = 0
    for ch in [['C4', 'E4', 'G4', 'C5', 'E5'], ['C4', 'D4', 'A4', 'D5', 'F5'], ['B3', 'D4', 'G4', 'D5', 'F5'], ['C4', 'E4', 'G4', 'C5', 'E5']]:
        for _ in range(2):
            lo, mid = ch[0], ch[1]
            s.note(harpsi, beat, 2, lo, .22); s.note(harpsi, beat + .25, 1.75, mid, .2)
            for i, n in enumerate([ch[2], ch[3], ch[4], ch[2], ch[3], ch[4]]):
                s.note(harpsi, beat + .5 + i * .25, .5, n, .2)
            beat += 2
    s.save('bach-2')

    # 3. Jesu, Joy of Man's Desiring, BWV 147 - the flowing triplets
    s = Song(84, 6.0)
    t = 1 / 3
    seq = ['G4', 'A4', 'B4', 'D5', 'C5', 'C5', 'E5', 'D5', 'D5', 'G5', 'F#5', 'G5', 'D5', 'B4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'D5', 'C5', 'B4', 'A4', 'B4', 'G4', 'F#4', 'G4']
    s.line(strings, 0, [(n, t) for n in seq] + [('G4', 1)], vol=.28)
    s.line(organ, 0, [(['G2', 'G3'], 3), (['E2', 'E3'], 3), (['D2', 'D3'], 2), (['G2', 'G3'], 2)], vol=.16)
    s.save('bach-3')

    # 4. Badinerie, Orchestral Suite No. 2 in B minor, BWV 1067
    s = Song(116, 5.6)
    seq = [('B5', .5), ('D6', .25), ('B5', .25), ('F#5', .5), ('B5', .25), ('F#5', .25), ('D5', .5), ('F#5', .25), ('D5', .25), ('B4', 1),
           ('F#4', .25), ('B4', .25), ('D5', .25), ('B4', .25), ('C#5', .25), ('B4', .25), ('C#5', .25), ('B4', .25), ('A#4', .25), ('C#5', .25), ('E5', .25), ('C#5', .25), ('D5', .5), ('B4', .5),
           ('B5', .5), ('D6', .25), ('B5', .25), ('F#5', .5), ('B5', .25), ('F#5', .25), ('D5', 1)]
    s.line(flute, 0, seq, vol=.3)
    s.line(harpsi, 0, [(['B2', 'F#3'], 1), (['B2', 'D3'], 1), (['B2', 'F#3'], 1), (['B2', 'D3'], 1), (['F#2', 'C#3'], 1), (['F#2', 'A#2'], 1), (['B2', 'F#3'], 1), (['B2', 'D3'], 1), (['B2', 'F#3'], 2)], vol=.16)
    s.save('bach-4')

    # 5. Minuet in G major (Notebook for Anna Magdalena Bach, BWV Anh. 114)
    s = Song(126, 6.0)
    s.line(harpsi, 0, [('D5', 1), ('G4', .5), ('A4', .5), ('B4', .5), ('C5', .5), ('D5', 1), ('G4', 1), ('G4', 1),
                       ('E5', 1), ('C5', .5), ('D5', .5), ('E5', .5), ('F#5', .5), ('G5', 1), ('G4', 1), ('G4', 1)], vol=.3)
    s.line(harpsi, 0, [(['G3', 'B3', 'D4'], 2), ('A3', 1), ('B3', 3), ('C4', 3), ('B3', 3)], vol=.18)
    s.save('bach-5')


# ================= ROCK (original, in a piano + heavy-guitar style) =================
def rock():
    # 1. lonely piano motif, then the band crashes in
    s = Song(100, 6.0)
    mot = [('E5', .5), ('B4', .5), ('G4', .5), ('B4', .5), ('D5', .5), ('B4', .5), ('G4', .5), ('B4', .5)]
    s.line(piano, 0, mot + mot, vol=.3)
    s.line(guitar, 4, [('E2', 1.5), ('C3', 1), ('G2', 1.5), ('D3', 2)], vol=.25)
    s.drums(4, 'x+k h s h k+k h s h', step=.5, vol=.5, bars=2)
    s.save('rock-1')

    # 2. palm-muted chugging riff with accents
    s = Song(120, 5.6)
    beat = 0
    for bar in range(3):
        for i in range(8):
            if i in (3, 6):
                s.note(guitar, beat, .5, 'G2' if i == 3 else 'F#2', .28)
            else:
                s.note(mute, beat, .25, 'E2', .32)
            beat += .5
    s.line(guitar, beat, [('E2', 2)], vol=.3)
    s.drums(0, 'k h s h k k s h', step=.5, vol=.5, bars=3)
    s.drums(12, 'x+k', vol=.5)
    s.save('rock-2')

    # 3. moody chords with a piano hook (Em - C - G - D)
    s = Song(96, 6.0)
    for i, (r, c) in enumerate([('E2', ['E4', 'G4', 'B4']), ('C3', ['C4', 'E4', 'G4']), ('G2', ['D4', 'G4', 'B4']), ('D3', ['D4', 'F#4', 'A4'])]):
        s.note(guitar, i * 2, 1.9, r, .22)
        s.note(pad, i * 2, 2, c[0], .1); s.note(pad, i * 2, 2, c[2], .1)
    s.line(piano, 0, [('B5', .5), ('G5', .5), ('E5', 1), ('C6', .5), ('G5', .5), ('E5', 1), ('B5', .5), ('G5', .5), ('D5', 1), ('A5', .5), ('F#5', .5), ('D5', 1)], vol=.28)
    s.drums(0, 'k h s h k h s h', step=.5, vol=.45, bars=2)
    s.save('rock-3')

    # 4. big anthem chorus (Am - F - C - G)
    s = Song(110, 5.6)
    for i, r in enumerate(['A2', 'F2', 'C3', 'G2']):
        s.note(guitar, i * 2, 1.9, r, .26)
        s.note(bass, i * 2, 1.9, r.replace('2', '1').replace('3', '2'), .25)
    s.line(lead, 0, [('E5', 1), ('C5', .5), ('A4', .5), ('F5', 1), ('C5', 1), ('G5', 1), ('E5', 1), ('D5', 1.5), ('B4', .5)], vol=.18)
    s.drums(0, 'x+k h s h k k s h', step=.5, vol=.5, bars=1)
    s.drums(4, 'k h s h k k s s', step=.5, vol=.5, bars=1)
    s.save('rock-4')

    # 5. fast syncopated riff
    s = Song(140, 5.6)
    riff = [('D2', .75), ('D2', .75), ('F2', .5), ('D2', .75), ('G2', .75), ('F2', .5)]
    b = s.line(guitar, 0, riff * 3, vol=.27, legato=.8)
    s.line(guitar, b, [('D2', 2)], vol=.3)
    s.drums(0, 'k h s h k h s+k h', step=.5, vol=.5, bars=3)
    s.drums(b, 'x+k', vol=.5)
    s.save('rock-5')


# ================= POP (original instrumentals) =================
def pop():
    four = 'k+h h c+h h k+h h c+h h'

    # 1. bright synth pluck hook over C - G - Am - F
    s = Song(118, 5.6)
    for i, (r, ch) in enumerate([('C3', ['C4', 'E4', 'G4']), ('G2', ['B3', 'D4', 'G4']), ('A2', ['C4', 'E4', 'A4']), ('F2', ['C4', 'F4', 'A4'])]):
        s.note(bass, i * 2, 1.9, r, .25)
        for n in ch:
            s.note(pad, i * 2, 2, n, .07)
    s.line(pluck, 0, [('E5', .5), ('G5', .5), ('C6', .5), ('G5', .5), ('D5', .5), ('G5', .5), ('B5', .5), ('G5', .5), ('E5', .5), ('A5', .5), ('C6', .5), ('A5', .5), ('F5', .5), ('A5', .5), ('C6', 1)], vol=.22)
    s.drums(0, four, step=.5, vol=.45, bars=3)
    s.save('pop-1')

    # 2. tropical marimba groove (F - Dm - Bb - C)
    s = Song(104, 6.0)
    pat = [.0, .75, 1.5, 2.0, 2.75, 3.25]
    for i, (r, ns) in enumerate([('F2', ['A4', 'C5', 'F5']), ('D2', ['A4', 'D5', 'F5']), ('Bb1', ['Bb4', 'D5', 'F5']), ('C2', ['G4', 'C5', 'E5'])]):
        s.note(bass, i * 2, .9, r, .25); s.note(bass, i * 2 + 1, .9, r, .2)
        for k, p in enumerate(pat[:3]):
            s.note(marimba, i * 2 + p * .66, .5, ns[k % 3], .25)
    s.line(marimba, 0.25, [('C6', .5), ('A5', .5), ('F5', 1), ('D6', .5), ('C6', .5), ('A5', 1), ('Bb5', .5), ('D6', .5), ('F6', 1), ('E6', 1.5)], vol=.2)
    s.drums(0, 'k h c h k h c h', step=.5, vol=.4, bars=3)
    s.save('pop-2')

    # 3. feel-good piano with claps (G - D - Em - C)
    s = Song(100, 6.0)
    for i, (r, ch) in enumerate([('G2', ['G3', 'B3', 'D4']), ('D2', ['F#3', 'A3', 'D4']), ('E2', ['G3', 'B3', 'E4']), ('C2', ['G3', 'C4', 'E4'])]):
        s.note(bass, i * 2, 1.9, r, .22)
        for k in range(4):
            for n in ch:
                s.note(piano, i * 2 + k * .5, .5, n, .1)
    s.line(piano, 0, [('B5', .5), ('A5', .5), ('G5', 1), ('A5', .5), ('F#5', .5), ('D5', 1), ('E5', .5), ('G5', .5), ('B5', 1), ('C6', .5), ('B5', .5), ('G5', 1)], vol=.25)
    s.drums(0, 'k . c . k k c .', step=.5, vol=.45, bars=2)
    s.save('pop-3')

    # 4. funky disco bass and guitar chops (Am7 - D9)
    s = Song(116, 5.6)
    bl = [('A2', .5), ('A3', .5), ('A2', .5), ('G3', .25), ('A3', .25), ('D3', .5), ('D4', .5), ('D3', .5), ('C4', .25), ('D4', .25)]
    s.line(bass, 0, bl * 3, vol=.3, legato=.7)
    for i in range(12):
        ch = ['G4', 'C5', 'E5'] if (i // 2) % 2 == 0 else ['F#4', 'C5', 'E5']
        for n in ch:
            s.note(pluck, i + .5, .2, n, .1)
    s.drums(0, 'k+h h s+h h k+h h s+h h', step=.5, vol=.42, bars=3)
    s.save('pop-4')

    # 5. sunny strum with a whistle-like lead (C - F - G - C)
    s = Song(124, 5.6)
    strum = [0, .5, .75, 1.25, 1.5]
    for i, ch in enumerate([['C4', 'E4', 'G4', 'C5'], ['C4', 'F4', 'A4', 'C5'], ['B3', 'D4', 'G4', 'B4'], ['C4', 'E4', 'G4', 'C5']]):
        for p in strum:
            for k, n in enumerate(ch):
                s.note(uke, i * 2 + p + k * .02, .5, n, .1)
    s.line(flute, 0, [('G5', .5), ('E5', .5), ('G5', .5), ('C6', .5), ('A5', .5), ('F5', .5), ('A5', 1), ('B5', .5), ('G5', .5), ('D6', .5), ('B5', .5), ('C6', 2)], vol=.25)
    s.drums(0, 'k h c h k k c h', step=.5, vol=.4, bars=3)
    s.save('pop-5')


if __name__ == '__main__':
    vivaldi(); bach(); rock(); pop()
