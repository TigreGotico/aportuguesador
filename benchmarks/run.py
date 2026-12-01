"""A/B: G2P on loan words in sentences, raw (A) and respelled (B).

Usage: python benchmarks/run.py [--lang pt-PT] [--gold benchmarks/gold.jsonl] [--out res.jsonl]

Engines: orthography2ipa, espeak-ng (command line) and epitran. An engine
that is not installed is reported and skipped. These engines are not
dependencies of the package.

Gold rows are {"id", "word", "lang", "ipa", "source"}, one per sentence id,
with IPA from a saved source. Without gold, the script prints the
transcriptions and no score.
"""
import argparse
import collections
import json
import re
import shutil
import subprocess
import unicodedata
from pathlib import Path

from aportuguesador import respell

HERE = Path(__file__).parent
WORD = re.compile(r"[^\W\d_]+")
nfc = lambda s: unicodedata.normalize("NFC", s)


def engines(lang):
    out = {}
    try:
        from orthography2ipa import G2P
        g = G2P(lang)
        out["o2i"] = g.transcribe
    except ImportError as e:
        print("skip o2i:", e)
    if shutil.which("espeak-ng"):
        voice = "pt-br" if lang == "pt-BR" else "pt"
        out["espeak"] = lambda w: subprocess.run(
            ["espeak-ng", "-q", "--ipa", "-v", voice, w],
            capture_output=True, text=True, check=True).stdout.strip()
    else:
        print("skip espeak-ng: not on PATH")
    try:
        import epitran
        out["epitran"] = epitran.Epitran("por-Latn").transliterate
    except ImportError as e:
        print("skip epitran:", e)
    return out


def segs(ipa):
    out = []
    for c in nfc(ipa).replace("ˈ", "").replace("ˌ", "").replace(".", "").replace(" ", ""):
        if out and (unicodedata.combining(c) or c in "ːʲʷ"):
            out[-1] += c
        else:
            out.append(c)
    return out


def ed(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="pt-PT")
    ap.add_argument("--sentences", default=HERE / "sentences.jsonl")
    ap.add_argument("--gold", default=HERE / "gold.jsonl")
    ap.add_argument("--out")
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.sentences, encoding="utf-8")]
    gold = {}
    if Path(a.gold).exists():
        gold = {g["id"]: g for g in map(json.loads, open(a.gold, encoding="utf-8"))
                if g["lang"] == a.lang}
    eng = engines(a.lang)
    res, status = [], collections.Counter()
    for r in rows:
        tok = next((m.group() for m in WORD.finditer(r["sentence"])
                    if m.group().casefold() == r["word"].casefold()), None)
        rs = respell(r["word"], a.lang)
        if tok is None or rs is None:
            status["target-not-found" if tok is None else "no-respelling"] += 1
            continue
        status["ok"] += 1
        rec = dict(id=r["id"], word=tok, respelled=rs, gold=gold.get(r["id"], {}).get("ipa"))
        for name, f in eng.items():
            rec[name + "_A"], rec[name + "_B"] = f(tok), f(rs)
        res.append(rec)
        print(json.dumps(rec, ensure_ascii=False))
    print("rows", len(rows), dict(status), "gold", len(gold))
    scored = [r for r in res if r["gold"]]
    for name in eng:
        for k in "AB":
            if scored:
                e = sum(ed(segs(r[f"{name}_{k}"]), segs(r["gold"])) for r in scored)
                n = sum(len(segs(r["gold"])) for r in scored)
                print(f"  {name} {k}: PER {e}/{n} = {e / n:.4f} on {len(scored)} rows")
    if not scored:
        print("  no gold rows for", a.lang, "- transcriptions only, no score")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in res)


if __name__ == "__main__":
    main()
