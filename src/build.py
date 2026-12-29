"""Embed words, splits and audio into game.html -> ../index.html"""
import json, pathlib
here = pathlib.Path(__file__).parent
words, audio, splits, phones = (json.loads((here / f"{f}.json").read_text()) for f in ("words", "audio", "splits", "phonemes"))
assert words.keys() == audio.keys() == splits.keys()
needed = {p for v in splits.values() for syl in v["c"] for _, p in syl if p != "-"} | {p for v in splits.values() for p in v.get("s", [])}
phones = {p: phones[p] for p in sorted(needed)}
html = (here / "game.html").read_text()
for tag, data in (("WORDS", words), ("AUDIO", audio), ("SPLITS", splits), ("PHONES", phones)):
    assert html.count(f"/*{tag}*/{{}}") == 1
    html = html.replace(f"/*{tag}*/{{}}", json.dumps(data, ensure_ascii=False))
(here.parent / "index.html").write_text(html)
print("index.html", len(html) // 1024, "KB")
