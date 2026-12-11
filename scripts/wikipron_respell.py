"""Write aportuguesador/data/wikipron.json.

Usage: python scripts/wikipron_respell.py wikipron_por_latn_bz_broad.tsv

Needs orthography2ipa. For each Priberam respelling, the pt-BR rules read
the respelling, and the script compares the segments with each reading
that the WikiPron list for Brazil gives the word. The list has no stress
marks, so the script does not compare the stress. A word whose segments
differ gets a pt-BR value:

- a respelling, made from the Priberam one by the edits of EDITS, that the
  rules read as a WikiPron reading;
- else ``null`` when the rules read the plain spelling at least as near to
  a WikiPron reading as they read the Priberam respelling;
- else no value, and the Priberam respelling stands in.

The script skips a word of wiktionary.json, a word with ``also_native``,
and a word of NO_EVIDENCE.
"""
import collections
import json
import re
import sys
from pathlib import Path

from orthography2ipa import G2P

DATA = Path(__file__).resolve().parent.parent / "aportuguesador" / "data"
SOURCE = "wikipron_por_latn_bz_broad.tsv"

# The en.wiktionary entry, the origin of the WikiPron row, has no reading that a person typed:
# its template has no respelling, so the page makes the reading from the letters. For
# "exabyte" a person typed the first part only ("eksabyte").
NO_EVIDENCE = {"bridge", "exabyte", "full", "socialite"}

VOWELS = "aeiouɐɛɔ"
EDITS = [
    (r"èr$", "er"), (r"èr(?=s$)", "er"), (r"è", "e"), (r"ò", "o"), (r"à", "a"),
    (r"âi", "êi"), (r"ôu", "ô"), (r"ou", "ô"),
    (r"ing$", "im"), (r"ing$", "in"), (r"([aeiouáéíóúâêô])ne$", r"\1m"), (r"([aeiouáéíóúâêô])me$", r"\1m"),
    (r"íne$", "im"), (r"úme$", "um"), (r"úne$", "um"), (r"ãte$", "ã"),
    (r"tch(?=[ei])", "t"), (r"tche$", "ti"), (r"dj(?=[ei])", "d"), (r"dje$", "di"),
    (r"se$", "s"), (r"te$", "t"), (r"que$", "c"), (r"gue$", "g"), (r"e$", ""), (r"e$", "i"),
    (r"^s(?=[ptckqmnl])", "is"), (r"^es(?=[ptckqmnl])", "is"),
    (r"^s[ei](?=[ptckqmnl])", "s"),  # the mute vowel of European Portuguese
    (r"^(?=[aeiouáéíóúâêôàèò])", "r"),  # an h that Brazil pronounces
    (r"â", "a"), (r"â", "ã"), (r"é", "ê"), (r"ê", "é"), (r"ó", "ô"), (r"ô", "ó"), (r"cs", "x"), (r"x", "cs"),
]


def segments(ipa: str) -> str:
    """Segments only; one symbol for a coda rhotic, [w] for [u] before a vowel."""
    ipa = re.sub(r"[ˈˌ. ]", "", ipa)
    ipa = re.sub(rf"u(?=[{VOWELS}])", "w", ipa)
    return re.sub(rf"[ɻʁɾ](?=$|[^{VOWELS}])", "R", ipa)


def distance(a: str, b: str) -> int:
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(row[j] + 1, new[-1] + 1, row[j - 1] + (x != y)))
        row = new
    return row[-1]


def candidates(word: str, base: str):
    """Respellings up to three edits from *base*, nearest first."""
    seen, frontier = {base}, [base]
    for _ in range(3):
        following = []
        for form in frontier:
            for pattern, repl in EDITS:
                if pattern.startswith("^(?=") and not word.startswith("h"):
                    continue
                new = re.sub(pattern, repl, form, count=1)
                if new not in seen:
                    seen.add(new)
                    following.append(new)
                    yield new
        frontier = following[:400]


def main(tsv: str) -> None:
    g2p = G2P("pt-BR")
    readings = collections.defaultdict(list)
    for line in Path(tsv).read_text(encoding="utf-8").splitlines():
        word, reading = line.split("\t")
        readings[word.lower()].append(reading)
    files = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in DATA.glob("*.json")}
    native = {w for name, data in files.items() for w, e in data.items() if "also_native" in e}
    skip = set(files["wiktionary"]) | native | NO_EVIDENCE
    out, count = {}, collections.Counter()
    for word, entry in sorted(files["priberam"].items()):
        base = entry.get("respell", {}).get("pt-PT")
        if base is None or word in skip:
            continue
        count["Priberam respellings"] += 1
        if word not in readings:
            count["no WikiPron reading"] += 1
            continue
        want = {segments(r): r for r in readings[word]}
        stand_in = segments(g2p.transcribe(base))
        if stand_in in want:
            count["the stand-in agrees"] += 1
            continue
        value = quoted = None
        for form in candidates(word, base):
            got = segments(g2p.transcribe(form))
            if got in want:
                value, quoted = form, want[got]
                break
        if value is None:
            plain = segments(g2p.transcribe(word))
            if min(distance(plain, r) for r in want) > min(distance(stand_in, r) for r in want):
                count["the stand-in is nearer than the spelling"] += 1
                continue
            quoted = want[min(want, key=lambda r: distance(plain, r))]
        count["respelling" if value else "null"] += 1
        out[word] = {"respell": {"pt-BR": value},
                     "source": [f"WikiPron, Portuguese (Brazil) broad list, '{word}': {quoted} ({SOURCE})"]}
    (DATA / "wikipron.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, n in count.items():
        print(f"{n}\t{name}")
    print(f"{len(out)}\twords written")


if __name__ == "__main__":
    main(sys.argv[1])
