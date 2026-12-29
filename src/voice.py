"""Shared by build_audio.py and build_phonemes.py: clean Kokoro takes and a Whisper forced-choice check.
Needs: pip install kokoro-onnx transformers torch soundfile; ffmpeg; Kokoro model files in argv[1]."""
import base64, pathlib, subprocess, sys, tempfile
import numpy as np, onnxruntime, soundfile as sf, torch
from functools import lru_cache
from kokoro_onnx import Kokoro
from transformers import WhisperForConditionalGeneration, WhisperProcessor

SR = 24000
torch.set_num_threads(8)
model = pathlib.Path(sys.argv[1])
limit = onnxruntime.SessionOptions(); limit.intra_op_num_threads = 8
tts = Kokoro.from_session(onnxruntime.InferenceSession(str(model / "kokoro-v1.0.onnx"), limit, providers=["CPUExecutionProvider"]), str(model / "voices-v1.0.bin"))
proc = WhisperProcessor.from_pretrained("openai/whisper-small.en")
asr = WhisperForConditionalGeneration.from_pretrained("openai/whisper-small.en").eval()
VOICES = ["af_heart", "af_bella", "af_sarah", "af_kore", "am_michael"]

level = lambda x, n=240: np.sqrt(np.maximum(np.convolve(x * x, np.ones(n) / n, "same"), 0))
norm = lambda x, peak=0.8: x * peak / np.abs(x).max()

@lru_cache(maxsize=None)
def say(text, voice, speed=0.8):
    """Speak text on its own. Kokoro puts a stray grunt before very short input, so it is spoken
    after a sentence and cut out at the pause. Returns None if the pause is unclear."""
    x = tts.create(f"nˈW lˈɪsən kˈɛɹfəli. {text}.", voice=voice, speed=speed, is_phonemes=True, trim=False)[0]
    on = np.where(level(x) > 0.003 * np.abs(x).max())[0]
    d = np.diff(on); i = np.argmax(d); a, b = on[i + 1], on[-1]
    return x[a - 240: b + 480] if d[i] > 0.2 * SR and 0.12 * SR < b - a < 1.3 * SR else None

def encode(x):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); sf.write(t / "t.wav", np.concatenate([np.zeros(1900), norm(x), np.zeros(2400)]), SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", t / "t.wav", "-ac", "1", "-b:a", "48k", "-map_metadata", "-1", t / "t.mp3"], check=True)
        return base64.b64encode((t / "t.mp3").read_bytes()).decode()

def choose(x, words):
    """rank words by how well Whisper thinks they transcribe x; returns (words best first, margin of the first)"""
    words = list(words)
    y = np.concatenate([np.zeros(4800), norm(x), np.zeros(4800)])
    n = int(len(y) * 16000 / SR); f = np.fft.rfft(y)[: n // 2 + 1]
    y = np.fft.irfft(f, n) * n / len(y)
    feats = proc(y, sampling_rate=16000, return_tensors="pt").input_features
    with torch.no_grad():
        enc = asr.model.encoder(feats)[0]
        forms = [(w, [50257, 50362] + proc.tokenizer.encode(f, add_special_tokens=False) + [50256]) for w in words for f in (f" {w}", f" {w.capitalize()}.")]
        n = max(len(i) for _, i in forms); ids = torch.tensor([i + [50256] * (n - len(i)) for _, i in forms])
        lp = asr(encoder_outputs=(enc.expand(len(forms), -1, -1),), decoder_input_ids=ids[:, :-1]).logits.log_softmax(-1)
    scores = {}
    for k, (w, i) in enumerate(forms):
        scores[w] = max(scores.get(w, -99), sum(lp[k, j, i[j + 1]].item() for j in range(1, len(i) - 1)))
    order = sorted(scores, key=scores.get, reverse=True)
    return order, scores[order[0]] - scores[order[1]]
