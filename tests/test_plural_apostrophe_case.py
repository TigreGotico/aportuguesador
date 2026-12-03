import pytest

from aportuguesador import respell, respell_text, spellings


@pytest.mark.parametrize("plural, singular", [("shows", "chou"), ("softwares", "softuére"), ("sites", "saite")])
def test_regular_plural_gets_the_singular_respelling_plus_s(plural, singular):
    assert respell(plural) == singular + "s"
    assert respell_text(f"os {plural}") == f"os {singular}s"


def test_regular_plural_spelling_of_a_vowel_ending_form():
    assert spellings("sites") == ["sítios"]
    assert spellings("maillots", "pt-BR") == ["maiôs"]


def test_hyphenated_key_plural_stays_whole():
    assert respell_text("os post-its") == "os post-its"


@pytest.mark.parametrize("word", ["rock’n’roll", "rock'n'roll", "Rock’n’Roll"])
def test_apostrophe_inside_a_word_is_one_token(word):
    assert respell_text(f"um {word} antigo") == f"um {word} antigo"


def test_apostrophe_key_is_still_found():
    assert respell_text("hors-d'oeuvre") == "hors-d'oeuvre"


def test_all_capitals_stay_all_capitals():
    assert respell_text("SOFTWARE") == "SOFTUÉRE"
    assert respell_text("SOFTWARES") == "SOFTUÉRES"


def test_capital_first_letter_stays_a_capital_first_letter():
    assert respell_text("Software") == "Softuére"
    assert respell_text("software") == "softuére"


@pytest.mark.parametrize("text", [
    "mister", "Mister", "MISTER", "in vitro", "casa", "gás", "lápis", "ás", "Gás", "ÁS", "LÁPIS", "mesas", "os ases",
])
def test_native_words_do_not_change(text):
    assert respell_text(text) == text


def test_native_guard_covers_the_plural():
    assert respell_text("os misters") == "os misters"
    assert respell_text("os misters", ambiguous=True) == "os místèrs"
