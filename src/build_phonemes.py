"""Generate src/phonemes.json (KK sound or syllable -> base64 mp3) for the word-splitting lessons.
Single sounds are cut out of clearly spoken Kokoro syllables, because a TTS voice cannot say them alone.
Each one is then checked: joined to parts of OTHER syllables it must make Whisper choose the right word.
Usage: see voice.py.
Extra arguments regenerate only those sounds."""
import json
from voice import *

here = pathlib.Path(__file__).parent
# rime -> consonant -> real word (the forced choices)
RIMES = {
 "æt": dict(p="pat", b="bat", k="cat", h="hat", f="fat", s="sat", r="rat", m="mat", v="vat", tʃ="chat"),
 "ɪp": dict(s="sip", z="zip", ʃ="ship", tʃ="chip", l="lip", r="rip", w="whip", d="dip", t="tip", h="hip", n="nip"),
 "ʌm": dict(j="yum", g="gum", d="dumb", θ="thumb", s="some", h="hum", m="mum", n="numb", r="rum", k="come"),
 "ɪn": dict(dʒ="gin", θ="thin", w="win", s="sin", ʃ="shin", f="fin", t="tin", k="kin", b="bin", p="pin"),
 "æn": dict(v="van", f="fan", m="man", r="ran", p="pan", k="can", d="Dan", t="tan", b="ban"),
 "ɪt": dict(kw="quit", p="pit", b="bit", f="fit", h="hit", k="kit", l="lit", n="knit", s="sit", w="wit"),
 "ɛt": dict(j="yet", g="get", l="let", m="met", n="net", dʒ="jet", b="bet", p="pet", s="set", v="vet", w="wet"),
 "ɛst": dict(z="zest", v="vest", w="west", b="best", r="rest", t="test", tʃ="chest", dʒ="jest", kw="quest", g="guest", n="nest"),
}
IPA = {"tʃ": "ʧ", "dʒ": "ʤ", "g": "ɡ", "r": "ɹ"}
CUT = {**dict.fromkeys(["p", "t", "k", "h", "tʃ"], "burst"), **dict.fromkeys("fsʃθ", "air"),
       **dict.fromkeys(["m", "n", "v", "z", "l", "r"], "hold"), **dict.fromkeys(["b", "d", "g", "dʒ", "w", "j", "kw"], "touch")}
# vowel -> (synthesis symbol, word heard when put between other h_ and _t / _d, F1, F2 of a typical female voice)
VOWELS = {"æ": ("æ", "hat", 800, 1850), "ɛ": ("ɛ", "het", 680, 1900), "ɪ": ("ɪ", "hit", 480, 2150), "ɑ": ("ɑː", "hot", 850, 1300),
          "ʌ": ("ʌ", "hut", 720, 1450), "i": ("iː", "heat", 370, 2750), "e": ("A", "hate", 500, 2350), "o": ("O", "hoat", 550, 1150),
          "u": ("uː", "hoot", 400, 1300), "aɪ": ("I", "height", 800, 1500), "aʊ": ("W", "howt", 850, 1500), "ɔ": ("ɔː", "hawt", 750, 1100), "ʊ": ("ʊ", "hood", 500, 1450)}
# these can end a word, so they are cut from open syllables, which keeps the glide at the end whole
OPEN = {"i": "he", "e": "hay", "o": "hoe", "u": "who", "aɪ": "high", "aʊ": "how", "ɔ": "haw"}
SYLLABLES = {"ˋlaɪ": ("lˈI", "lie"), "ən": ("ˈʌn", "un"), "ˋræb": ("ɹˈæb", "rab"), "bɪt": ("bˈɪt", "bit"), "ˋæp": ("ˈæp", "app"), "pḷ": ("pˈʊl", "pull"),
 "ˋɪn": ("ˈɪn", "in"), "sɛkt": ("sˈɛkt", "sect"), "ˋɑk": ("ˈɑːk", "ock"), "tə": ("tˈʌ", "tuh"), "pəs": ("pˈʌs", "pus"), "ʌm": ("ˈʌm", "um"),
 "ˋbrɛl": ("bɹˈɛl", "brell"), "lə": ("lˈʌ", "luh"), "ˋjɛl": ("jˈɛl", "yell"), "lo": ("lˈO", "low"), "ˋzi": ("zˈiː", "zee"), "brə": ("bɹˈʌ", "bruh"),
 "ˋvɛr": ("vˈɛɹ", "vair"), "ˋbɛr": ("bˈɛɹ", "bear"), "rɪ": ("ɹˈi", "ree"), "ju": ("jˈuː", "you")}

def voice_start(x):
    w, top = 720, np.abs(x).max()
    for i in range(0, len(x) - 2 * w, 120):
        a = x[i:i + 2 * w] - x[i:i + 2 * w].mean()
        if np.abs(a).max() < 0.12 * top: continue
        c = np.correlate(a, a, "full")[len(a) - 1:]
        if c[SR // 350:SR // 80].max() / c[0] > 0.45: return i + w // 2
    return 0

def band(x, lo=550, hi=3500):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f[(q < lo) | (q > hi)] = 0
    e = level(np.fft.irfft(f, len(x)), 480); return e / e.max()

vowel_opens = lambda x: np.where(band(x) > 0.35)[0][0]
vowel_ends = lambda x: np.where(band(x) > 0.25)[0][-1]

def fade(x, a=0.004, b=0.03):
    x = x.copy(); a, b = min(int(a * SR), len(x) // 4), min(int(b * SR), len(x) // 3)
    x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x

def stretch(x, seconds):
    """repeat the steady middle, joining where the waveforms line up best"""
    n, want, core = SR // 100, int(seconds * SR), x[len(x) // 4:]
    ramp, out = np.linspace(0, 1, n), x.copy()
    while len(out) < want and len(core) > 3 * n:
        tail = out[-n:]
        o = max(range(0, len(core) // 2 - n // 2, 4), key=lambda o: np.dot(tail, core[o:o + n]) / (np.linalg.norm(core[o:o + n]) + 1e-9))
        out = np.concatenate([out[:-n], tail * (1 - ramp) + core[o:o + n] * ramp, core[o + n:]])
    return out[:want]

def consonant(key, v, voice, speed):
    x = say("".join(IPA.get(c, c) for c in ([key] if key in IPA else key)) + "ˈ" + v + "t", voice, speed)
    if x is None: return None
    kind = CUT[key]
    if kind in ("burst", "air"):
        i = voice_start(x)
        y = x[: i if i > 0.03 * SR else vowel_opens(x)]
        if len(y) < 0.03 * SR: return None
        return stretch(y[: len(y) - SR // 100], 0.35) if kind == "air" else y
    i = vowel_opens(x)
    if kind == "touch": return x[: i + int(0.06 * SR)]
    y = x[: max(0, i - SR // 125)]
    return stretch(y, 0.35) if len(y) > 0.04 * SR else None

def vowel(sym, voice, speed, open_end):
    x = say(f"hˈ{sym}" if open_end else f"hˈ{sym}d", voice, speed)
    if x is None: return None
    return x[voice_start(x):] if open_end else x[voice_start(x): vowel_ends(x)]

def formants(x):
    y = np.interp(np.arange(0, len(x), SR / 11000), np.arange(len(x)), x)
    mid = y[len(y) // 3: len(y) // 3 + 330]; mid = np.append(mid[0], mid[1:] - 0.95 * mid[:-1]) * np.hamming(len(mid))
    r = np.correlate(mid, mid, "full")[len(mid) - 1:][:13]
    R = r[np.abs(np.subtract.outer(np.arange(12), np.arange(12)))]
    roots = np.roots(np.concatenate([[1], -np.linalg.solve(R + 1e-6 * r[0] * np.eye(12), r[1:])]))
    f = sorted(np.angle(z) * 11000 / 2 / np.pi for z in roots if z.imag > 0 and abs(z) > 0.8)
    return [round(a) for a in f if a > 200][:2]

def rime(r, voice):
    x = next(x for sp in (0.8, 0.75, 0.85, 0.7, 0.9) if (x := say("hˈ" + r, voice, sp)) is not None); return x[vowel_opens(x) - SR // 100:]

def candidates(key):
    """yields (clip, tests passed, tests run, note)"""
    for voice in VOICES:
        for speed in (0.7, 0.85):
            if key in SYLLABLES:
                text, spelling = SYLLABLES[key]; x = say(text, voice, speed)
                if x is None: continue
                order, _ = choose(x, [s for _, s in SYLLABLES.values()])
                yield x, int(spelling in order[:2]), 1, order[:3]
            elif key in ("ŋ",):
                a = say("sˈɪŋ", voice, speed); b = say("sˈɪt", voice, 0.8)
                if a is None or b is None: continue
                head = b[: vowel_ends(b)]
                y = a[np.where(band(a) > 0.5)[0][-1] + SR // 50:]
                if len(y) < 0.05 * SR: continue
                y = stretch(y[: int(0.2 * SR)], 0.35)
                order, _ = choose(np.concatenate([head, y]), ["sing", "sit", "sin", "sill", "sick", "sip"])
                yield y, int(order[0] == "sing"), 1, order[:3]
            elif key in VOWELS or key == "ə":
                sym, word, f1, f2 = VOWELS["ʌ" if key == "ə" else key]
                y = vowel(sym, voice, speed, key in OPEN)
                if y is None: continue
                h = next((c for v in ("ʌ", "ɛ", "ɑː") if (c := consonant("h", v, voice, 0.8)) is not None), np.zeros(0))
                if key in OPEN:
                    word = OPEN[key]; order, _ = choose(np.concatenate([h, y]), OPEN.values())
                else:
                    b = rime("æt", voice); t = b[vowel_ends(b):]
                    order, _ = choose(np.concatenate([h, y, t]), [v[1] for v in VOWELS.values()])
                got = formants(y)
                near = key in ("aɪ", "aʊ") or len(got) == 2 and abs(got[0] - f1) < 0.3 * f1 and abs(got[1] - f2) < 0.25 * f2
                yield y, int(word in order[:2]) + int(near), 2, (order[:3], got)
            else:
                for v in ("ʌ", "ɛ", "ɑː"):
                    y = consonant(key, v, voice, speed)
                    if y is None: continue
                    tests = [(r, w[key]) for r, w in RIMES.items() if key in w][:3]
                    note = [choose(np.concatenate([fade(y, b=0.01), rime(r, voice)]), RIMES[r].values())[0][0] for r, _ in tests]
                    yield y, sum(n == w for n, (_, w) in zip(note, tests)), len(tests), note

splits = json.loads((here / "splits.json").read_text())
needed = sorted({p for v in splits.values() for syl in v["c"] for _, p in syl if p != "-"} | {p for v in splits.values() for p in v.get("s", [])})
target = here / "phonemes.json"
out = json.loads(target.read_text()) if sys.argv[2:] and target.exists() else {}
bad = []
for key in sys.argv[2:] or needed:
    best = None
    for x, good, n, note in candidates(key):
        if best is None or good > best[1]: best = (x, good, n, note)
        if good == n: break
    x, good, n, note = best
    if good < n: bad.append(key)
    print(f"{key}\t{good}/{n}\t{note}\t{len(x)/SR:.2f}s", flush=True)
    out[key] = encode(fade(x))
target.write_text(json.dumps(out))
print("not fully confirmed:", bad)
