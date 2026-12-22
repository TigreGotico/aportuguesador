"""Attested Portuguese adaptations of foreign words.

:func:`spell` gives an adapted spelling and :func:`respell` gives a
pronunciation respelling for G2P input. Each value comes from a saved
dictionary page; a word with no value gives ``None``.
"""
from __future__ import annotations

import functools
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from aportuguesador.version import __version__

LANGS = ("pt-PT", "pt-BR", "pt-US-x-calif", "pt-US-x-mineiro")
_LANG_KEYS = {lang.casefold(): lang for lang in LANGS}
_DATA = Path(__file__).parent / "data"
_WORD = re.compile(r"[^\W\d_]+(?:[-'\u2019][^\W\d_]+)*")
_VOWEL_END = "aeiouáàâãéêíóôõúü"
_TITLES = frozenset({"Mister", "Mr.", "Mrs.", "Miss", "Sir", "Lady", "Dr."})
_TITLE_WORDS = frozenset(w for t in _TITLES for w in (t.rstrip("."), t.rstrip(".").upper()))
_TITLE_SEP = " \t\r.«»“”\"'("
_RUN_GAP = re.compile(r"[ \t\r«»“”\"'()]*")


# Merge order. When sources give different forms, the first source's form comes first.
SOURCES = ("portal", "adapted", "aulete", "priberam", "assis2007", "wikipron", "wiktionary", "parreira1969", "espindola2014")


@functools.lru_cache(maxsize=None)
def entries() -> Dict[str, dict]:
    """All entries, merged over the data files in :data:`SOURCES` order.

    ``spell`` and ``equivalent`` map a lang to a list of forms. ``respell``
    maps a lang to one form.
    """
    merged: Dict[str, dict] = {}
    for name in SOURCES:
        data = json.loads((_DATA / f"{name}.json").read_text(encoding="utf-8"))
        for word, entry in data.items():
            out = merged.setdefault(word, {"spell": {}, "equivalent": {}, "respell": {}, "source": []})
            if "also_native" in entry:
                out["also_native"] = entry["also_native"]
            for field in ("spell", "equivalent"):
                for lang, forms in entry.get(field, {}).items():
                    have = out[field].setdefault(lang, [])
                    have.extend(f for f in forms if f not in have)
            out["respell"].update(entry.get("respell", {}))
            out["source"].extend(entry["source"])
    return merged


def _lang(lang: str) -> str:
    known = _LANG_KEYS.get(lang.casefold())
    if known:
        return known
    raise ValueError(f"unsupported lang {lang!r}; use one of {LANGS}")


def _find(word: str) -> Tuple[Optional[dict], bool]:
    """The entry of *word*, or of its singular when *word* is a regular -s plural."""
    key = word.casefold()
    known = entries()
    if key in known:
        return known[key], False
    if key.endswith("s") and key[:-1] in known:
        return known[key[:-1]], True
    return None, False


def spellings(word: str, lang: str = "pt-PT") -> List[str]:
    """Every attested adapted spelling of *word* in *lang*, in source order.

    For a regular -s plural of a key, each singular form that ends in a vowel
    gets an ``s``. A form that ends in a consonant has an irregular plural
    and is left out.
    """
    entry, plural = _find(word)
    forms = entry["spell"].get(_lang(lang), []) if entry else []
    if plural:
        return [f + "s" for f in forms if f[-1] in _VOWEL_END]
    return forms


def spell(word: str, lang: str = "pt-PT") -> Optional[str]:
    """The first attested adapted spelling of *word* in *lang*, or ``None``."""
    forms = spellings(word, lang)
    return forms[0] if forms else None


def equivalent(word: str, lang: str = "pt-PT") -> Optional[str]:
    """A Portuguese word or phrase to use in place of *word*, or ``None``.

    An equivalent is a different word, not an adaptation of *word*.
    """
    forms = entries().get(word.casefold(), {}).get("equivalent", {}).get(_lang(lang), [])
    return forms[0] if forms else None


def respell(word: str, lang: str = "pt-PT") -> Optional[str]:
    """The pronunciation respelling of *word* in *lang*, or ``None``.

    A respelling is G2P input. It is not a spelling of the word. When the
    data has no respelling for *lang*, the respelling of another variety
    stands in, in :data:`LANGS` order. A ``null`` for *lang* in the data
    stops that: a source of *lang* gives another sound, and no respelling
    states it. The plural of a key gets an ``s``, except after ``s``, ``z``
    or ``x``. A key that ends in ``s`` and has no respelling for *lang* in any
    variety takes the respelling of its singular the same way.
    """
    entry, plural = _find(word)
    lang = _lang(lang)
    values = entry["respell"] if entry else {}
    if entry and not plural and not any(v for v in values.values()) and lang not in values:
        key = word.casefold()
        if key.endswith("s") and key[:-1] in entries():
            entry, plural = entries()[key[:-1]], True
            values = entry["respell"]
    out = values[lang] if lang in values else next((values[o] for o in LANGS if values.get(o)), None)
    if plural and out:
        return None if out[-1] in "szx" else out + "s"
    return out


def _name_starts(text: str) -> set:
    """Start offsets of the words of *text* that belong to a name.

    A name is a title before a capitalised word, then the capitalised words
    that follow it. Only spaces, quotes and brackets may stand between its
    words, so a mark or a line break ends it. The full stop of a title
    abbreviation does not.
    """
    starts = set()
    run_end = -1
    for m in _WORD.finditer(text):
        word = m.group()
        if word in _TITLE_WORDS:
            # A title heads a name when a capitalised word or a line break follows it.
            dot = text[m.end():m.end() + 1] == "."
            nxt = text[m.end():m.end() + 10].lstrip(_TITLE_SEP)[:1]
            if (not dot or word + "." in _TITLES) and (nxt.isupper() or nxt == "\n"):
                starts.add(m.start())
                run_end = m.end() + dot
            else:
                run_end = -1
        elif run_end >= 0 and word[0].isupper() and _RUN_GAP.fullmatch(text, run_end, m.start()):
            starts.add(m.start())
            run_end = m.end()
        else:
            run_end = -1
    return starts


def respell_text(text: str, lang: str = "pt-PT", ambiguous: bool = False) -> str:
    """Replace each word of *text* that has a respelling; keep the others.

    A replacement keeps the case of the word: all capitals stay all capitals,
    and a capital first letter stays a capital first letter. A word with an
    apostrophe inside (``rock'n'roll``) is one word. A hyphenated
    word that is a key is one word. Any other hyphenated word is respelled part
    by part. A word that is also a native Portuguese or Latin word
    (``also_native`` in its entry, for example ``mister`` and ``in``) stays
    unchanged unless *ambiguous* is true.
    """
    _lang(lang)
    kept = _name_starts(text) if any(w in text for w in _TITLE_WORDS) else set()

    def one(word: str) -> str:
        entry, _ = _find(word)
        if not ambiguous and entry and "also_native" in entry:
            return word
        out = respell(word, lang)
        if out is None:
            return word
        if len(word) > 1 and word.isupper():
            return out.upper()
        return out[0].upper() + out[1:] if word[0].isupper() else out

    def sub(m: re.Match) -> str:
        word = m.group()
        if m.start() in kept and word[0].isupper() and ("-" in word or respell(word, lang) is not None):
            return word
        if "-" in word and _find(word)[0] is None:
            return "-".join(one(part) for part in word.split("-"))
        return one(word)

    return _WORD.sub(sub, text)


__all__ = ["LANGS", "SOURCES", "entries", "spell", "spellings", "equivalent", "respell", "respell_text", "__version__"]
