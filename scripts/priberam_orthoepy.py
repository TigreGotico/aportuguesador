"""Extract the orthoepy |...| of a loan word from a saved Priberam page.

Usage: python scripts/priberam_orthoepy.py priberam_<word>.html ...

A page can hold several entries for one headword ("mister 1", "mister 2").
The loan entry is the one with «Origem: palavra inglesa» (or another
foreign language). When no entry names a foreign origin, the first
orthoepy on the page is used.
"""
import html
import re
import sys

_TAG = re.compile(r"<[^>]+>")
_FOREIGN = re.compile(r"Origem: palavra (inglesa|francesa|italiana|alemã|espanhola|castelhana|latina|japonesa)")


def page_text(raw: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(_TAG.sub(" ", raw)))


def orthoepy(raw: str, word: str):
    """The |...| after the loan entry heading of *word*, or None."""
    text = page_text(raw)
    w = re.escape(word)
    heads = list(re.finditer(rf"\b{w}( \d+)? {w}( \d+)? \|([^|]+)\|", text, re.IGNORECASE))
    if not heads:
        return None
    for i, m in enumerate(heads):
        stop = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        if _FOREIGN.search(text, m.end(), stop):
            return m.group(3)
    return heads[0].group(3)

if __name__ == "__main__":
    for path in sys.argv[1:]:
        word = re.sub(r"^priberam_|\.html$", "", path.rsplit("/", 1)[-1])
        print(word, orthoepy(open(path, encoding="utf-8").read(), word), sep="\t")
