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
from typing import Dict, List, Optional

from aportuguesador.version import __version__

LANGS = ("pt-PT", "pt-BR")
_DATA = Path(__file__).parent / "data"
_WORD = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*")


# Merge order. When sources give different forms, the first source's form comes first.
SOURCES = ("portal", "adapted", "aulete", "priberam")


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


def spellings(word: str, lang: str = "pt-PT") -> List[str]:
    """Every attested adapted spelling of *word* in *lang*, in source order."""
    return entries().get(word.casefold(), {}).get("spell", {}).get(_lang(lang), [])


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

    A respelling is G2P input. It is not a spelling of the word.
    """
    return entries().get(word.casefold(), {}).get("respell", {}).get(_lang(lang))


def respell_text(text: str, lang: str = "pt-PT", ambiguous: bool = False) -> str:
    """Replace each word of *text* that has a respelling; keep the others.

    A replacement keeps the case of the first letter of the word. A hyphenated
    word that is a key is one word. Any other hyphenated word is respelled part
    by part. A word that is also a native Portuguese or Latin word
    (``also_native`` in its entry, for example ``mister`` and ``in``) stays
    unchanged unless *ambiguous* is true.
    """
    _lang(lang)
    known = entries()

    def one(word: str) -> str:
        if not ambiguous and "also_native" in known.get(word.casefold(), ()):
            return word
        out = respell(word, lang)
        if out is None:
            return word
        return out[0].upper() + out[1:] if word[0].isupper() else out

    def sub(m: re.Match) -> str:
        word = m.group()
        if "-" in word and word.casefold() not in known:
            return "-".join(one(part) for part in word.split("-"))
        return one(word)

    return _WORD.sub(sub, text)


__all__ = ["LANGS", "SOURCES", "entries", "spell", "spellings", "equivalent", "respell", "respell_text", "__version__"]
