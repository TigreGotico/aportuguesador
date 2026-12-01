"""Build benchmarks/gold_pt_pt.jsonl from the pinned Infopédia IPA dataset.

Usage: python benchmarks/build_gold.py --loanwords <tugaphone loanwords.json>

The selected words are the keys of tugaphone's loanwords.json plus the
words in aportuguesador/data. Needs huggingface_hub (not a dependency).
"""
import argparse
import json
from pathlib import Path

from huggingface_hub import hf_hub_download

from aportuguesador import entries

HERE = Path(__file__).parent
REPO, FILE = "TigreGotico/infopedia-pt-ipa", "infopedia_pt_ipa.jsonl"
SHA = "e8f7acad51983577baa894b589ca564251aa0979"
# Rows of the dataset at SHA with a wrong transcription.
EXCLUDE = {
    "blitz": "source row copies blitzkrieg",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loanwords", required=True)
    a = ap.parse_args()
    words = set(json.load(open(a.loanwords, encoding="utf-8"))) | set(entries())
    words = {w.casefold() for w in words} - set(EXCLUDE)
    path = hf_hub_download(REPO, FILE, repo_type="dataset", revision=SHA)
    rows, seen = [], set()
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        w = r["word"].casefold()
        if w in words and w not in seen:
            seen.add(w)
            rows.append(r)
    rows.sort(key=lambda r: r["word"].casefold())
    with open(HERE / "gold_pt_pt.jsonl", "w", encoding="utf-8") as f:
        for i, r in enumerate(rows, 1):
            f.write(json.dumps({"id": f"g{i:04d}", "word": r["word"], "lang": "pt-PT",
                                "ipa": r["ipa"], "source": f"{REPO}@{SHA}"},
                               ensure_ascii=False) + "\n")
    print("selected words", len(words), "gold rows", len(rows))


if __name__ == "__main__":
    main()
