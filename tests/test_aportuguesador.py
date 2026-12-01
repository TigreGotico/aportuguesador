"""Each expected value is quoted from the saved source page named beside it."""
import re

import pytest

from aportuguesador import entries, respell, respell_text, spell

# Priberam DLPO orthoepy, |...| in priberam_<word>.html. Priberam gives no
# variety label, so the values are filed under pt-PT.
PRIBERAM = {
    "airbag": "erbegue",
    "exabyte": "ècsabáite",
    "glucagon": "glucagóne",
    "hardware": "àrduére",
    "kumquat": "cunquáte",
    "maillot": "màiô",
    "marketing": "márqueting",
    "password": "passuôrde",
    "poster": "pósstèr",
    "software": "softuére",
    "sweater": "suétèr",
}


@pytest.mark.parametrize("word,expected", sorted(PRIBERAM.items()))
def test_priberam_respell_pt_pt(word, expected):
    assert respell(word, "pt-PT") == expected


@pytest.mark.parametrize("word", sorted(PRIBERAM))
def test_priberam_gives_no_pt_br_respelling(word):
    assert respell(word, "pt-BR") is None


def test_maillot_spell():
    # aulete_maillot.html: «pal. francesa aportuguesada em maiô».
    # Priberam «Ver maiô» is a cross-reference to a sense labelled Brasil.
    assert spell("maillot", "pt-BR") == "maiô"
    assert spell("maillot", "pt-PT") is None


def test_respelling_is_never_a_spelling():
    assert spell("password", "pt-PT") is None


def test_unknown_word_gives_none():
    assert spell("whisky") is None
    assert respell("whisky") is None


def test_case_insensitive_lookup():
    assert respell("Password", "pt-pt") == "passuôrde"


def test_unsupported_lang_raises():
    with pytest.raises(ValueError):
        respell("password", "en")


def test_respell_text_replaces_only_known_words():
    assert respell_text("O hardware e o software são caros.") == \
        "O àrduére e o softuére são caros."


def test_every_entry_names_a_saved_file():
    for word, entry in entries().items():
        for source in entry["source"]:
            assert re.search(r"\(\w+_[\w-]+\.html\)$", source), (word, source)


def test_respell_text_keeps_initial_capital():
    assert respell_text("Software e Hardware.") == "Softuére e Àrduére."
