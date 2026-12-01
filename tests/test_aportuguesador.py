"""Each expected value is quoted from the saved source page named beside it."""
import json
import re
import sys
from pathlib import Path

import pytest

from aportuguesador import (SOURCES, entries, equivalent, respell, respell_text, spell,
                            spellings)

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
    # portal-estrangeirismos-m.html: maillot, «Adaptação» maiô (a pt-PT source).
    assert spell("maillot", "pt-BR") == "maiô"
    assert spell("maillot", "pt-PT") == "maiô"


def test_respelling_is_never_a_spelling():
    assert spell("password", "pt-PT") is None


def test_unknown_word_gives_none():
    assert spell("zzyzx") is None
    assert spellings("zzyzx") == []
    assert equivalent("zzyzx") is None
    assert respell("zzyzx") is None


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
            assert re.search(r"\([\w.-]+\.html\)$", source), (word, source)


def test_respell_text_keeps_initial_capital():
    assert respell_text("Software e Hardware.") == "Softuére e Àrduére."


DATA = Path(__file__).parent.parent / "aportuguesador" / "data"


def test_every_data_file_is_merged():
    assert sorted(p.stem for p in DATA.glob("*.json")) == sorted(SOURCES)


@pytest.mark.parametrize("name,words", [
    # Rows of the collected TSVs: 1381 Portal rows give 1323 headwords (homographs
    # share a key); 40 pairs give 26 words; 11 existing + 297 more Priberam words.
    ("portal", 1323), ("adapted", 26), ("aulete", 1), ("priberam", 308)])
def test_entry_counts(name, words):
    assert len(json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))) == words


def test_whisky():
    # portal-estrangeirismos-w.html: whisky, «Adaptação» uísque.
    # senado-manual-comunicacao-estrangeirismo.html: «uísque, em vez de whisky».
    assert spell("whisky", "pt-PT") == "uísque"
    assert spell("whisky", "pt-BR") == "uísque"


def test_penalty_per_norm():
    # portal-estrangeirismos-p.html: penalty, «Adaptação» penálti.
    # ciberduvidas-o-aportuguesamento-de-vocabulos-estrangeiros-25807.html:
    # «pênalti ( penálti ou grande penalidade em Portugal)».
    assert spellings("penalty", "pt-PT") == ["penálti"]
    assert spellings("penalty", "pt-BR") == ["pênalti"]
    assert equivalent("penalty", "pt-PT") == "grande penalidade"


def test_airbag_equivalent():
    # portal-estrangeirismos-a.html: airbag, «Equivalente» almofada de ar.
    assert equivalent("airbag", "pt-PT") == "almofada de ar"
    assert spell("airbag", "pt-PT") is None
    assert equivalent("airbag", "pt-BR") is None


def test_stress_per_norm():
    # ciberduvidas: «propõe stresse» (ACL, Portugal); «a forma brasileira, estresse».
    assert spell("stress", "pt-PT") == "stresse"
    assert spell("stress", "pt-BR") == "estresse"


def test_firewall_respelling():
    # priberam_firewall.html: |fàiareuól|.
    assert respell("firewall", "pt-PT") == "fàiareuól"


def test_portal_keeps_origin_and_domain():
    assert entries()["airbag"]["source"][0].endswith("(portal-estrangeirismos-a.html)")
    portal = json.loads((DATA / "portal.json").read_text(encoding="utf-8"))
    assert portal["airbag"]["origin"] == ["inglês"]
    assert portal["airbag"]["domain"] == ["automóvel"]


def test_equivalent_cells_are_split():
    # portal-estrangeirismos-d.html: download, «Equivalente» «descarregar; baixar».
    # portal-estrangeirismos-e.html: editing, «Equivalente» «edição, editoração».
    portal = json.loads((DATA / "portal.json").read_text(encoding="utf-8"))
    assert portal["download"]["equivalent"]["pt-PT"] == ["descarregar", "baixar"]
    assert equivalent("download", "pt-PT") == "descarregar"
    assert portal["editing"]["equivalent"]["pt-PT"] == ["edição", "editoração"]
    assert equivalent("editing", "pt-PT") == "edição"


def test_mister_uses_the_loan_entry():
    # priberam_mister.html: «mister 1» |tér| is the native noun; «mister 2»
    # |místèr| has «Origem: palavra inglesa».
    assert respell("mister", "pt-PT") == "místèr"


# Shape of priberam_mister.html after the tags are removed.
MISTER_PAGE = ("mister 1 mister 1 |tér| |tér| ( mis·ter ) nome masculino 1. Cargo. "
               "mister 2 mister 2 |místèr| nome masculino Ver míster . Origem: palavra inglesa. ")


def test_extractor_takes_the_loan_entry():
    sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
    from priberam_orthoepy import orthoepy
    assert orthoepy(MISTER_PAGE, "mister") == "místèr"
    assert orthoepy("software software |softuére| nome masculino", "software") == "softuére"
    assert orthoepy("no entry here", "software") is None
