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
_DATA = Path(__file__).parent / "data"
_WORD = re.compile(r"[^\W\d_]+(?:[-'\u2019][^\W\d_]+)*")
_VOWEL_END = "aeiouáàâãéêíóôõúü"
_TITLES = frozenset({"Mister", "Mr.", "Mrs.", "Miss", "Sir", "Lady", "Dr."})
_TITLE_WORDS = frozenset(w for t in _TITLES for w in (t.rstrip("."), t.rstrip(".").upper()))
_TITLE_SEP = " .«»“”\"'"


# Merge order. When sources give different forms, the first source's form comes first.
SOURCES = ("portal", "adapted", "aulete", "priberam", "parreira1969", "espindola2014")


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
    for known in LANGS:
        if lang.casefold() == known.casefold():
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

    A respelling is G2P input. It is not a spelling of the word. The plural
    of a key gets an ``s``, except after ``s``, ``z`` or ``x``.
    """
    entry, plural = _find(word)
    out = entry["respell"].get(_lang(lang)) if entry else None
    if plural and out:
        return None if out[-1] in "szx" else out + "s"
    return out


def _kept_as_name(text: str, m: re.Match) -> bool:
    """True when the word of *m* is a title before a capitalised word, or follows a title."""
    word = m.group()
    if word in _TITLE_WORDS:
        return text[m.end():m.end() + 10].lstrip(_TITLE_SEP)[:1].isupper()
    before = text[max(0, m.start() - 10):m.start()].rstrip(_TITLE_SEP).split()
    return bool(before) and before[-1] in _TITLE_WORDS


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
        if word[0].isupper() and respell(word, lang) is not None and _kept_as_name(text, m):
            return word
        if "-" in word and _find(word)[0] is None:
            return "-".join(one(part) for part in word.split("-"))
        return one(word)

    return _WORD.sub(sub, text)


__all__ = ["LANGS", "SOURCES", "entries", "spell", "spellings", "equivalent", "respell", "respell_text", "__version__"]
