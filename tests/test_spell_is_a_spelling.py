import pytest

from aportuguesador import respell_text, spell, spellings

# Each value is the Portal column «Adaptação» of its saved page, not «Equivalente».
SOURCE_ADAPTATION = {
    "site": "sítio",
    "raffiné": "requintado",
    "roulement": "rotação",
    "sauté": "salteado",
}


@pytest.mark.parametrize("word,expected", sorted(SOURCE_ADAPTATION.items()))
def test_source_adaptation_rows_are_pinned(word, expected):
    assert spell(word, "pt-PT") == expected
    assert spellings(word, "pt-PT") == [expected]


@pytest.mark.parametrize("title", ["Mister", "Mr.", "Mrs.", "Miss", "Sir", "Lady", "Dr."])
def test_name_after_a_title_is_kept(title):
    assert respell_text(f"O {title} Chips chegou.").endswith(" Chips chegou.")


def test_loanword_at_sentence_start_is_respelled():
    assert respell_text("Chips chegou.") == "Chipes chegou."


def test_control_sentences_keep_dev_output():
    assert respell_text("O software é caro.") == "O softuére é caro."
    assert respell_text("Software chegou.") == "Softuére chegou."
    assert respell_text("A password é longa.") == "A passuôrde é longa."
