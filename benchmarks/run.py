"""A/B: G2P on loan words, raw (A) and respelled (B), scored against gold.

Usage: python benchmarks/run.py [--gold benchmarks/gold_pt_pt.jsonl]

Engines: orthography2ipa, espeak-ng (command line) and epitran. An engine
that is not installed is reported and skipped. These engines are not
dependencies of the package.

The script writes benchmarks/results.json and the table in docs/benchmarks.md.
"""
import argparse
import json
import re
import shutil
import subprocess
import unicodedata
from pathlib import Path

from aportuguesador import respell

HERE = Path(__file__).parent
DOC = HERE.parent / "docs" / "benchmarks.md"
BEGIN, END = "<!-- results:begin -->", "<!-- results:end -->"
VOWELS = set("aeiouɐɛɔəɨɪʊyøœɑɒʌæɜɯɤ")
OPTIONAL = re.compile(r"\([^)]*\)")


def engines(lang):
    out = {}
    try:
        from orthography2ipa import G2P
        from importlib.metadata import version
        out[f"orthography2ipa {version('orthography2ipa')}"] = G2P(lang).transcribe
    except ImportError as e:
        print("skip orthography2ipa:", e)
    if shutil.which("espeak-ng"):
        voice = "pt-br" if lang == "pt-BR" else "pt"
        ver = subprocess.run(["espeak-ng", "--version"], capture_output=True, text=True).stdout.split()[3]
        out[f"espeak-ng {ver} {voice}"] = lambda w: subprocess.run(
            ["espeak-ng", "-q", "--ipa", "-v", voice, w],
            capture_output=True, text=True, check=True).stdout.strip()
    else:
        print("skip espeak-ng: not on PATH")
    try:
        import epitran
        from importlib.metadata import version
        out[f"epitran {version('epitran')} por-Latn"] = epitran.Epitran("por-Latn").transliterate
    except ImportError as e:
        print("skip epitran:", e)
    return out


# Infopédia writes the tap as r and the strong rhotic as ʀ.
FOLD = str.maketrans({"g": "ɡ", "r": "ɾ", "ʀ": "ʁ", "ˌ": None})


def clean(ipa):
    """NFC, mandatory form only: a parenthesised optional segment is dropped."""
    return OPTIONAL.sub("", unicodedata.normalize("NFC", ipa)).translate(FOLD)


def segs(ipa):
    out = []
    for c in clean(ipa).replace("ˈ", "").replace(".", "").replace(" ", "").replace("‍", ""):
        if out and (unicodedata.combining(c) or c in "ːʲʷ"):
            out[-1] += c
        else:
            out.append(c)
    return out


def vowel(seg):
    return unicodedata.normalize("NFD", seg)[0] in VOWELS


def stressed_vowel(ipa):
    """The first vowel after the primary stress mark. A form with one vowel
    and no mark is stressed on it. Otherwise None."""
    s = clean(ipa)
    if "ˈ" in s:
        tail = segs(s.split("ˈ", 1)[1])
    else:
        tail = segs(s)
        if sum(map(vowel, tail)) != 1:
            return None
    return next(filter(vowel, tail), None)


def ed(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]


def best(hyp, gold):
    """The gold variant (comma-separated) with the fewest edits from hyp."""
    return min(gold.split(","), key=lambda g: ed(segs(hyp), segs(g)))


def score(pairs):
    """pairs: (hypothesis, gold). PER, stressed-vowel accuracy, word exact.
    Each row scores against its best gold variant."""
    pairs = [(h, best(h, g)) for h, g in pairs]
    e = sum(ed(segs(h), segs(g)) for h, g in pairs)
    n = sum(len(segs(g)) for _, g in pairs)
    sv = [(stressed_vowel(h), stressed_vowel(g)) for h, g in pairs]
    sv = [(h, g) for h, g in sv if g is not None]
    return {"rows": len(pairs), "per": round(e / n, 4),
            "stressed_vowel_acc": round(sum(h == g for h, g in sv) / len(sv), 4),
            "stressed_vowel_rows": len(sv),
            "word_exact": round(sum(segs(h) == segs(g) for h, g in pairs) / len(pairs), 4)}


def table(results):
    lines = ["| Engine | Arm | Rows | PER | Stressed vowel | Word exact |",
             "| :--- | :--- | ---: | ---: | ---: | ---: |"]
    for name, arms in results["engines"].items():
        for arm, label in (("A_all", "A, all rows"), ("A_respelled", "A, rows with B"),
                           ("B_respelled", "B, rows with B")):
            s = arms[arm]
            lines.append(f"| {name} | {label} | {s['rows']} | {s['per']:.3f} | "
                         f"{s['stressed_vowel_acc']:.3f} | {s['word_exact']:.3f} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", default=HERE / "gold_pt_pt.jsonl")
    a = ap.parse_args()
    gold = [json.loads(l) for l in open(a.gold, encoding="utf-8")]
    lang = gold[0]["lang"]
    eng = engines(lang)
    withb = [g for g in gold if respell(g["word"], lang)]
    print("gold rows", len(gold), "rows with a respelling", len(withb))
    results = {"lang": lang, "gold": Path(a.gold).name, "source": gold[0]["source"],
               "gold_rows": len(gold), "respelled_rows": [g["word"] for g in withb],
               "engines": {}}
    for name, f in eng.items():
        results["engines"][name] = {
            "A_all": score([(f(g["word"]), g["ipa"]) for g in gold]),
            "A_respelled": score([(f(g["word"]), g["ipa"]) for g in withb]),
            "B_respelled": score([(f(respell(g["word"], lang)), g["ipa"]) for g in withb]),
        }
        print(name, json.dumps(results["engines"][name]))
    (HERE / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1) + "\n",
                                       encoding="utf-8")
    doc = DOC.read_text(encoding="utf-8")
    head, rest = doc.split(BEGIN, 1)
    DOC.write_text(head + BEGIN + "\n" + table(results) + "\n" + END + rest.split(END, 1)[1],
                   encoding="utf-8")


if __name__ == "__main__":
    main()
