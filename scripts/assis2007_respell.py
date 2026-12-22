"""Write aportuguesador/data/assis2007.json.

Usage: python scripts/assis2007_respell.py

Assis 2007, section 4.2.1.1, p. 152, says that Brazilian speakers adapt an
English s before a consonant by inserting [i] before it. The script applies
that rule to the respelling of each word that has a pt-PT respelling and no
pt-BR value of its own: a word starts with s and a consonant letter, but not
sh and not sc before e or i, and no source gives it a pt-BR respelling (a
``null`` counts) or a pt-BR adapted spelling.

The new respelling is the pt-PT one with an ``i`` before the initial s. A
pt-PT respelling that starts with a mute ``se`` and then a consonant
(``sepá``) loses the ``e``. The rows are an inference from the rule, not a form
that the source prints.
"""
import json
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "aportuguesador" / "data"
SOURCES = ("portal", "adapted", "aulete", "priberam", "wikipron", "wiktionary", "parreira1969", "espindola2014")
SOURCE = "assis2007_adaptacoes_fonologicas_estrangeirismos_ingles_pb_unesp.pdf"
START = re.compile(r"s[^\W\d_aeiouhy]")
CONSONANT = r"[^\W\d_aeiouáàâãéèêíóôõúüy]"
MUTE = re.compile(rf"s[ei](?={CONSONANT})")
CLUSTER = re.compile(rf"s{CONSONANT}")
NOTE = ("Assis 2007, 4.2.1.1, p. 152: «a estratégia geral utilizada por falantes brasileiros para adaptar tais "
        "grupos consonânticos consiste na inserção da vogal anterior alta [i]». The pt-BR respelling is an inference "
        f"from this rule, not a form that the source prints ({SOURCE})")


def respell_pt_br(pt_pt: str) -> str | None:
    """The pt-PT respelling with the initial vowel, or None when it has no s + consonant."""
    base = "s" + pt_pt[2:] if MUTE.match(pt_pt) else pt_pt
    return "i" + base if CLUSTER.match(base) else None


def main() -> None:
    files = {name: json.loads((DATA / f"{name}.json").read_text(encoding="utf-8")) for name in SOURCES}
    count = Counter()
    out = {}
    for word in sorted({w for data in files.values() for w in data}):
        if not START.match(word) or word.startswith("sh") or re.match(r"sc[ei]", word):
            continue
        count["words that start with s and a consonant"] += 1
        pt_pt = None
        for data in files.values():
            pt_pt = data.get(word, {}).get("respell", {}).get("pt-PT", pt_pt)
        if not pt_pt:
            count["no pt-PT respelling"] += 1
        elif any("pt-BR" in data.get(word, {}).get("respell", {}) for data in files.values()):
            count["has a pt-BR respelling"] += 1
        elif any(data.get(word, {}).get("spell", {}).get("pt-BR") for data in files.values()):
            count["has an adapted pt-BR spelling"] += 1
        elif respell_pt_br(pt_pt) is None:
            count["has a pt-PT respelling that starts with s and a vowel"] += 1
        else:
            out[word] = {"respell": {"pt-BR": respell_pt_br(pt_pt)}, "source": [NOTE]}
    (DATA / "assis2007.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, n in count.items():
        print(f"{n}\t{name}")
    print(f"{len(out)}\twords written")


if __name__ == "__main__":
    main()
