"""Generate src/audio.json (word -> base64 mp3) with Kokoro TTS (Apache-2.0).
Whisper must prefer the word over the 15 game words that sound most like it. Usage: see voice.py.
Extra arguments regenerate only those words."""
import difflib, json
from voice import *

here = pathlib.Path(__file__).parent
words = json.loads((here / "words.json").read_text())
target = here / "audio.json"
out = json.loads(target.read_text()) if sys.argv[2:] else {}
bad = []
for w in sys.argv[2:] or words:
    ph = {"dog": "dˈɔɡ"}.get(w) or tts.tokenizer.phonemize(w, "en-us")  # match the KK shown in the game
    near = sorted(words, key=lambda o: -difflib.SequenceMatcher(None, words[w][0], words[o][0]).ratio())[:16]
    first = None
    for voice, speed in [(v, s) for v in VOICES for s in (0.8, 0.75, 0.88)]:
        x = say(ph, voice, speed)
        if x is None: continue
        order, margin = choose(x, near)
        if first is None: first = x
        if order[0] == w: break
    else:
        x = first; bad.append(w)
    print(w, ph, voice, speed, f"{len(x)/SR:.2f}s", order[:3], f"{margin:.1f}", "" if w not in bad else "MISS", flush=True)
    out[w] = encode(x)
target.write_text(json.dumps(out))
print("not confirmed:", bad)
