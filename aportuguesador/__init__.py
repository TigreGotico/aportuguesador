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
from typing import Dict, Optional

from aportuguesador.version import __version__

LANGS = ("pt-PT", "pt-BR")
_DATA = Path(__file__).parent / "data"
_WORD = re.compile(r"[^\W\d_]+")


@functools.lru_cache(maxsize=None)
def entries() -> Dict[str, dict]:
    """All entries, merged over the data files. Each file is one source."""
    merged: Dict[str, dict] = {}
    for path in sorted(_DATA.glob("*.json")):
        for word, entry in json.loads(path.read_text(encoding="utf-8")).items():
            out = merged.setdefault(word, {"spell": {}, "respell": {}, "source": []})
            out["spell"].update(entry.get("spell", {}))
            out["respell"].update(entry.get("respell", {}))
            out["source"].append(entry["source"])
    return merged


def _lang(lang: str) -> str:
    for known in LANGS:
        if lang.casefold() == known.casefold():
            return known
    raise ValueError(f"unsupported lang {lang!r}; use one of {LANGS}")


def spell(word: str, lang: str = "pt-PT") -> Optional[str]:
    """The attested adapted spelling of *word* in *lang*, or ``None``."""
    return entries().get(word.casefold(), {}).get("spell", {}).get(_lang(lang))


def respell(word: str, lang: str = "pt-PT") -> Optional[str]:
    """The pronunciation respelling of *word* in *lang*, or ``None``.

    A respelling is G2P input. It is not a spelling of the word.
    """
    return entries().get(word.casefold(), {}).get("respell", {}).get(_lang(lang))


def respell_text(text: str, lang: str = "pt-PT") -> str:
    """Replace each word of *text* that has a respelling; keep the others."""
    _lang(lang)
    return _WORD.sub(lambda m: respell(m.group(), lang) or m.group(), text)


__all__ = ["LANGS", "entries", "spell", "respell", "respell_text", "__version__"]
