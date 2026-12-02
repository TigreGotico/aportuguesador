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


def _r(word):
    return PRIBERAM[word]["respell"]["pt-PT"]


def test_hyphenated_keys_stay_whole():
    for word in ("post-it", "sit-in", "check-in", "in-octavo"):
        assert respell_text(f"o {word}") == f"o {word}"


def test_hyphenated_non_key_is_respelled_part_by_part():
    assert respell_text("pop-rock") == f"{_r('pop')}-{_r('rock')}"
    assert respell_text("Pop-rock") == f"{_r('pop').capitalize()}-{_r('rock')}"


def test_guarded_part_of_a_non_key_compound_stays():
    assert respell_text("Mister-Smith") == "Mister-Smith"
    assert respell_text("in-rock") == f"in-{_r('rock')}"


def test_other_hyphenated_words_unchanged():
    assert respell_text("Wi-Fi e e-mail") == "Wi-Fi e e-mail"
