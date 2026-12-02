import json
from pathlib import Path

from aportuguesador import respell_text

PRIBERAM = json.loads(
    (Path(__file__).parent.parent / "aportuguesador" / "data" / "priberam.json").read_text(encoding="utf-8"))


def test_native_noun_mister_is_kept():
    assert respell_text("É mister que o governo actue.") == "É mister que o governo actue."


def test_latin_in_is_kept():
    assert respell_text("A fertilização in vitro e a prova in loco.") == \
        "A fertilização in vitro e a prova in loco."


def test_true_loan_is_still_respelled():
    password = PRIBERAM["password"]["respell"]["pt-PT"]
    assert password == "passuôrde"
    assert respell_text("A password é longa.") == f"A {password} é longa."


def test_opt_in_restores_the_respelling_of_ambiguous_keys():
    assert respell_text("É mister que o governo actue.", ambiguous=True) == "É místèr que o governo actue."
    assert respell_text("prova in loco", ambiguous=True) == "prova íne loco"


def test_capital_of_a_kept_word_is_kept():
    assert respell_text("Mister Smith") == "Mister Smith"


def test_capital_of_a_respelled_word_is_kept():
    assert respell_text("Rock e ROCK") == "Róque e Róque"


def test_hyphenated_words_that_are_not_keys_stay_whole():
    assert respell_text("o post-it e o sit-in") == "o post-it e o sit-in"
    assert respell_text("Wi-Fi e e-mail") == "Wi-Fi e e-mail"
