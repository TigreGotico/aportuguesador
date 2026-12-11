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


# Priberam orthoepy of words with no pt-BR value in the data.
STAND_IN = {
    "airbag": "erbegue", "byte": "báite", "cheesecake": "chisequêique", "exabyte": "ècsabáite", "kumquat": "cunquáte",
    "maillot": "màiô",
    "password": "passuôrde", "poster": "pósstèr", "software": "softuére", "sweater": "suétèr",
}


@pytest.mark.parametrize("word,expected", sorted(STAND_IN.items()))
def test_a_respelling_stands_in_for_a_variety_with_none(word, expected):
    assert "pt-BR" not in entries()[word]["respell"]
    assert respell(word, "pt-BR") == respell(word, "pt-PT") == expected


# en.wiktionary, a phonemic reading of the Brazil line of each entry; the file
# of each word is enwiktionary_<word>_<revision>.html.
WIKTIONARY_BR = {
    "bacon": "bêicon",        # /ˈbej.kõ/
    "bluetooth": "blutufe",   # /ˌbluˈtu.fi/
    "boot": "bute",           # /ˈbu.t͡ʃi/
    "browser": "bráuzer",     # /ˈbɾaw.zeʁ/
    "desktop": "dèsquitópi",  # /ˌdɛs.kiˈtɔ.pi/
    "driver": "dráiver",      # /ˈdɾaj.veʁ/
    "google": "gúgou",        # /ˈɡu.ɡow/
    "hall": "ról",            # /ˈʁɔw/
    "hertz": "rérts",         # /ˈʁɛʁts/
    "hobby": "róbi",          # /ˈʁɔ.bi/
    "jeans": "dins",          # /ˈd͡ʒĩs/
    "laser": "lêizer",        # /ˈlej.zeʁ/
    "led": "lédi",            # /ˈlɛ.d͡ʒi/
    "megabit": "mègabíte",    # /ˌmɛ.ɡaˈbi.t͡ʃi/
    "offline": "òfiláine",    # /ˌɔ.fiˈlaj.ni/
    "quilobyte": "quilobáite",  # /ˌki.loˈbaj.t͡ʃi/
    "upgrade": "apigrêide",   # /a.piˈɡɾej.d͡ʒi/
    "volt": "vôlti",          # /ˈvow.t͡ʃi/
    "wi-fi": "waifái",        # /ˌwajˈfaj/
    "windows": "uíndous",     # /uˈĩ.dows/
    "youtube": "iutube",      # /iwˈtu.bi/
    "antidumping": "antidãpim",  # /ˌɐ̃.t͡ʃiˈdɐ̃.pĩ/
    "hardware": "rárdwér",    # /ˈʁaʁ.dwɛʁ/
    "highlander": "railânder",  # /ʁajˈlɐ̃.deʁ/
    "halloween": "ralouím",   # 'Halloween', /ˌʁa.lo(w)ˈĩ/
    "pickup": "picape",       # 'pick-up', /piˈka.pi/
    "barman": "barmém",               # /baʁˈmẽj̃/
    "black": "bléqui",                # /ˈblɛ.ki ˈfɾaj.dej/ of 'Black Friday'
    "cashback": "quèchibéqui",        # /kɛʃ.(i)ˈbɛ.ki/
    "chatbot": "chatibóte",           # /ʃa.t͡ʃiˈbɔ.t͡ʃi/
    "closet": "clôzete",              # /ˈklo.ze.t͡ʃi/
    "crash": "créche",                # /ˈkɾɛ.ʃi/
    "emoticon": "emoticom",           # /e.mo.t͡ʃiˈkõ/
    "friday": "fráidei",              # /ˈblɛ.ki ˈfɾaj.dej/ of 'Black Friday'
    "glamour": "glamur",              # /ɡlaˈmuʁ/
    "home": "roume",                  # /ˈʁo(w).mi ˈɔ.fi.si/ of 'home office'
    "office": "ófici",                # /ˈʁo(w).mi ˈɔ.fi.si/ of 'home office'
    "powerpoint": "pauerpôínti",      # /ˌpaw.eʁˈpo.ĩ.t͡ʃi/
    "smartwatch": "ismartiuóti",      # /iz.maʁ.t͡ʃiˈwɔ.t͡ʃi/
    "telemarketing": "tèlemárquetim", # /ˌtɛ.leˈmaʁ.ke.t͡ʃĩ/
    "touchpad": "tatchpédi",          # /tat͡ʃˈpɛ.d͡ʒi/
    "wireless": "wairilés",           # /ˌwaj.ɾiˈlɛs/
}
# The pt-PT value of words in wiktionary.json: Priberam where it has an orthoepy,
# else the reading that the entry prints for Portugal, else none.
WIKTIONARY_PT = {
    "boot": "bute",            # Portugal /ˈbu.tɨ/
    "hertz": "érts",           # Portugal /ˈɛɾt͡ʃ/
    "led": "léd",              # Portugal /ˈlɛd/
    "offline": "òfláine",      # Portugal /ˌɔfˈlaj.nɨ/
    "quilobyte": "quilòbáite",  # Portugal /ˌki.lɔˈbaj.tɨ/
    "volt": "vólt",            # Portugal /ˈvɔlt/
    "youtube": "iutube",       # Portugal /iwˈtu.bɨ/
    "bacon": "béicòn", "browser": "bráuzèr", "desktop": "dèsquetóp", "driver": "dráivèr",
    "hobby": "óbi", "jeans": "djínes", "megabit": "megabite", "laser": "lâizèr", "hall": "óle",
    "bluetooth": "blutúte", "halloween": "àlôuíne", "hardware": "àrduére", "pickup": "picâp",
}


@pytest.mark.parametrize("word,expected", sorted(WIKTIONARY_BR.items()))
def test_wiktionary_respell_pt_br(word, expected):
    assert respell(word, "pt-BR") == expected


@pytest.mark.parametrize("word,expected", sorted(WIKTIONARY_PT.items()))
def test_a_brazilian_respelling_leaves_the_pt_pt_value(word, expected):
    assert respell(word, "pt-PT") == expected


# WikiPron Portuguese (Brazil), wikipron_por_latn_bz_broad.tsv: the reading beside each word.
WIKIPRON_BR = {
    "boom": "búm",        # b ũ
    "hit": "ríte",        # ʁ i t͡ʃ i
    "hype": "ráipe",      # ʁ a j p i
    "ranking": "rânquim",  # ʁ ɐ̃ k ĩ
    "thriller": "tríler",  # t ɾ i l e ʁ
    "zoom": "zúm",        # z ũ
}


@pytest.mark.parametrize("word,expected", sorted(WIKIPRON_BR.items()))
def test_wikipron_respell_pt_br(word, expected):
    assert respell(word, "pt-BR") == expected
    assert respell(word, "pt-PT") == entries()[word]["respell"]["pt-PT"] != expected


def test_each_priberam_word_has_one_pt_br_state():
    priberam = json.loads((DATA / "priberam.json").read_text(encoding="utf-8"))
    states = [entries()[word]["respell"] for word in priberam]
    assert sum(1 for r in states if r.get("pt-BR")) == 109
    assert sum(1 for r in states if "pt-BR" in r and r["pt-BR"] is None) == 13
    assert sum(1 for r in states if "pt-BR" not in r) == 186


def test_a_null_stops_the_stand_in():
    # jazz: WikiPron Brazil d͡ʒ ɛ s; Priberam |jáze|. Google: the entry prints Portugal /ˈɡu.ɡɐl/.
    assert entries()["jazz"]["respell"] == {"pt-PT": "jáze", "pt-BR": None}
    assert respell("jazz", "pt-BR") is None and respell("jazz", "pt-PT") == "jáze"
    assert entries()["google"]["respell"] == {"pt-BR": "gúgou", "pt-PT": None}
    assert respell("google", "pt-PT") is None
    # webcam: the entry prints a reading for Brazil only, and Priberam has no orthoepy
    assert entries()["webcam"]["respell"] == {"pt-BR": "webicã", "pt-PT": None}
    assert respell_text("O Google toca jazz.", "pt-BR") == "O Gúgou toca jazz."
    assert respell_text("O Google toca jazz.", "pt-PT") == "O Google toca jáze."


def test_each_wiktionary_source_quotes_the_reading_of_each_variety_it_fills():
    data = json.loads((DATA / "wiktionary.json").read_text(encoding="utf-8"))
    priberam = json.loads((DATA / "priberam.json").read_text(encoding="utf-8"))
    assert set(WIKTIONARY_BR) <= set(data)
    for word, entry in data.items():
        source, = entry["source"]
        assert re.fullmatch(
            rf"en\.wiktionary, '[^']+', revision (\d+): Brazil /[^/]+/(, Portugal /[^/]+/)? "
            rf"\(enwiktionary_{re.escape(word)}_\1\.html\)", source), source
        # The entry is the word, its spelling with a hyphen ('pick-up' for pickup),
        # or an entry of two words that has the word ('home office' for home).
        assert word.replace("-", "") in re.search(r"'([^']+)'", source).group(1).casefold().replace("-", "").split()
        assert entry["respell"]["pt-BR"]
        if "Portugal" in source:
            assert "pt-PT" in entry["respell"], word
        else:
            # no reading for Portugal: Priberam decides, or the pt-BR respelling does not stand in
            assert entry["respell"].get("pt-PT", "priberam") in ("priberam", None), word
            assert ("pt-PT" in entry["respell"]) != (word in priberam), word


def test_each_wikipron_source_quotes_a_reading_and_fills_only_pt_br():
    data = json.loads((DATA / "wikipron.json").read_text(encoding="utf-8"))
    priberam = json.loads((DATA / "priberam.json").read_text(encoding="utf-8"))
    for word, entry in data.items():
        source, = entry["source"]
        assert re.fullmatch(
            rf"WikiPron, Portuguese \(Brazil\) broad list, '{re.escape(word)}': \S+( \S+)* "
            rf"\(wikipron_por_latn_bz_broad\.tsv\)", source), source
        assert list(entry["respell"]) == ["pt-BR"] and word in priberam
        assert entry["respell"]["pt-BR"] != priberam[word]["respell"]["pt-PT"]


def test_the_plural_of_a_stand_in_respelling_and_the_text_function():
    assert respell("bytes", "pt-BR") == "báites"
    assert respell("volts", "pt-BR") == "vôltis"
    assert respell_text("Um disco de 2 terabytes e 60 hertz.", "pt-BR") == "Um disco de 2 tèrabáites e 60 rérts."
    assert respell_text("O Wi-Fi e o Bluetooth do Windows.", "pt-BR") == "O Waifái e o Blutufe do Uíndous."
    assert respell("zzyzx", "pt-BR") is None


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
            assert re.search(r"\([\w.-]+\.(html|pdf|tsv)\)$", source), (word, source)


def test_respell_text_keeps_initial_capital():
    assert respell_text("Software e Hardware.") == "Softuére e Àrduére."


DATA = Path(__file__).parent.parent / "aportuguesador" / "data"


def test_every_data_file_is_merged():
    assert sorted(p.stem for p in DATA.glob("*.json")) == sorted(SOURCES)


@pytest.mark.parametrize("name,words", [
    # Rows of the collected TSVs: 1381 Portal rows give 1323 headwords (homographs
    # share a key); 40 pairs give 26 words; 11 existing + 297 more Priberam words.
    ("portal", 1323), ("adapted", 26), ("aulete", 1), ("priberam", 308), ("assis2007", 17), ("wikipron", 69), ("wiktionary", 61),
    # Printed pp. 128-134 of Parreira's list; Espindola's adapted verbs and nouns.
    ("parreira1969", 144), ("espindola2014", 11)])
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


# Parreira 1969, printed pp. 128-134 of Boletim do Instituto Historico da Ilha
# Terceira XXIX-XXXIII. Row: loan | English | Portuguese.
CALIF = "pt-US-x-calif"
PARREIRA = {
    "store": ["estôa"],                    # p. 130: estôa | store | loja, armazém
    "knife": ["naifa"],                    # p. 131
    "sweater": ["suera"],                  # p. 133
    "nightgown": ["naigão", "naitegão"],   # p. 131
    "senator": ["saneta", "seneita"],      # p. 133
    "bicycle": ["baicicla"],               # p. 128, printed «bycicle»
    "very well": ["vèruel"],               # p. 134
}


@pytest.mark.parametrize("word,expected", sorted(PARREIRA.items()))
def test_parreira_calif_spellings(word, expected):
    assert spellings(word, CALIF) == expected
    assert spell(word, CALIF) == expected[0]


def test_calif_spellings_never_answer_other_varieties():
    assert spellings("store", CALIF) == ["estôa"]
    assert spell("store", CALIF) == "estôa"
    for lang in ("pt-PT", "pt-BR", "pt-US-x-mineiro"):
        assert spell("store", lang) is None
        assert spellings("store", lang) == []


def test_parreira_gloss_and_place_rows():
    assert equivalent("store", CALIF) == "loja, armazém"
    assert spell("hollywood", CALIF) == "Àliude"
    assert equivalent("hollywood", CALIF) is None


# Espindola 2014, MA thesis (UnB); PDF page numbers.
MINEIRO = "pt-US-x-mineiro"
ESPINDOLA = {
    "park": ["parquear"],                  # p. 132 «parquear (estacionar)»
    "set up": ["serapiar", "serapá"],      # p. 132 «serapá ou serapiar (arrumar)»
    "vacuum": ["vequiar", "vecar"],        # pp. 132-133, p. 34
    "mop": ["mapiar"],                     # p. 23
    "quit": ["coitei"],                    # p. 22
    "lay off": ["layoffar"],               # p. 89
    "print": ["printar"],                  # p. 26
    "apply": ["aplicar"],                  # p. 22
    "application": ["aplicação"],          # p. 132
    "busy": ["bisado"],                    # p. 132 «muito ocupado»
    "department of motor vehicles": ["moura"],   # p. 132
}


@pytest.mark.parametrize("word,expected", sorted(ESPINDOLA.items()))
def test_espindola_mineiro_spellings(word, expected):
    assert spellings(word, MINEIRO) == expected


@pytest.mark.parametrize("word", sorted(ESPINDOLA))
def test_mineiro_spellings_never_answer_other_varieties(word):
    for lang in ("pt-PT", "pt-BR", CALIF):
        assert not set(spellings(word, lang)) & set(ESPINDOLA[word])


def test_espindola_glosses():
    assert equivalent("park", MINEIRO) == "estacionar"
    assert equivalent("busy", MINEIRO) == "muito ocupado"


def test_unadapted_english_is_not_stored():
    for word in ("bag", "small", "clorox", "windex", "appointment"):
        assert spell(word, MINEIRO) is None


# Outputs of respell_text on origin/dev; each sentence must stay as dev gives it.
CONTROLS = [
    ("O Mister Chips chegou.", "O Mister Chips chegou."),
    ("o mister da equipa ganhou", "o mister da equipa ganhou"),
    ("Comprei um software novo.", "Comprei um softuére novo."),
    ("O site tem um link.", "O saite tem um linque."),
    ("SOFTWARE", "SOFTUÉRE"),
    ("Software livre é bom.", "Softuére livre é bom."),
    ("O hardware do computador falhou.", "O àrduére do computador falhou."),
    ("Ele usa o email todo dia.", "Ele usa o email todo dia."),
    ("O sweater é azul.", "O suétèr é azul."),
    ("Ela comprou um poster para a sala.", "Ela comprou um pósstèr para a sala."),
    ("O mister da equipa falou com o treinador.", "O mister da equipa falou com o treinador."),
    ("Ligue para o Dr. Silva hoje.", "Ligue para o Dr. Silva hoje."),
    ("A Mrs. Smith entrou na sala.", "A Mrs. Smith entrou na sala."),
    ("O airbag salvou o condutor.", "O erbegue salvou o condutor."),
    ("Usei o password errado no portátil.", "Usei o passuôrde errado no portátil."),
    ("Ele trabalha no marketing da empresa.", "Ele trabalha no márqueting da empresa."),
    ("Eu gosto de fazer scroll no ecrã.", "Eu gosto de fazer scroll no ecrã."),
    ("O Lady Gaga cantou ontem.", "O Lady Gaga cantou ontem."),
    ("Miss Ana chegou cedo.", "Miss Ana chegou cedo."),
]


@pytest.mark.parametrize("text,expected", CONTROLS)
def test_control_sentence_unchanged(text, expected):
    assert respell_text(text) == expected


def test_title_word_before_name_is_kept():
    assert respell_text("Sir Gates") == "Sir Gates"


@pytest.mark.parametrize("title", ["Mister", "Mr.", "Mrs.", "Miss", "Sir", "Lady", "Dr."])
def test_each_title_before_a_name_is_kept(title):
    assert respell_text(f"{title} Software") == f"{title} Software"


def test_upper_case_title_keeps_name():
    assert respell_text("MISTER CHIPS") == "MISTER CHIPS"


@pytest.mark.parametrize("text", ["Mr. «Chips»", 'Mr. "Chips"', "Mr. “Chips”"])
def test_quoted_name_after_title_is_kept(text):
    assert respell_text(text) == text


def test_hyphenated_name_after_title_is_kept():
    assert respell_text("Mr. Chip-Show") == "Mr. Chip-Show"


def test_title_in_brackets_keeps_name():
    assert respell_text("(Mr. Chips)") == "(Mr. Chips)"


def test_title_word_before_line_break_is_kept():
    assert respell_text("Sir\nShow") == "Sir\nChou"


def test_full_stop_after_non_abbreviation_title_ends_sentence():
    assert respell_text("Lady.  Software novo") == "Lady.  Softuére novo"


def test_name_after_long_gap_is_kept():
    assert respell_text("Mister Ann Warner Chips") == "Mister Ann Warner Chips"


def test_comma_ends_name_run():
    assert respell_text("Mr. Chips, Software livre") == "Mr. Chips, Softuére livre"


@pytest.mark.parametrize("mark", ["!", "?", ":", ";"])
def test_end_mark_ends_name_run(mark):
    assert respell_text(f"Mr. Chips{mark} Show hoje.") == f"Mr. Chips{mark} Chou hoje."


def test_full_stop_after_title_abbreviation_keeps_name():
    assert respell_text("Mrs. Show hoje.") == "Mrs. Show hoje."


def test_title_before_crlf_is_kept_as_before_lf():
    assert respell_text("Sir\r\nShow") == "Sir\r\nChou"


# aportuguesador/data/portal.json lists `shorts` with an equivalent and no respelling;
# priberam.json gives |chórte| for `short`. WikiPron pt-BR prints `shorts ʃ ɔ ɾ t͡ʃ i s`.
@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
def test_an_entry_with_no_respelling_takes_the_plural_of_its_singular(lang):
    assert entries()["shorts"]["respell"] == {}
    assert respell("shorts", lang) == "chórtes"
    assert respell("Shorts", lang) == "chórtes"


def test_an_entry_with_a_respelling_keeps_it_over_the_singular(monkeypatch):
    table = {k: dict(v) for k, v in entries().items()}
    table["shorts"] = {**table["shorts"], "respell": {"pt-BR": "xórtis"}}
    monkeypatch.setattr("aportuguesador.entries", lambda: table)
    assert respell("shorts", "pt-BR") == "xórtis"
    assert respell("shorts", "pt-PT") == "xórtis"


def test_a_null_for_the_lang_stops_the_plural_derivation(monkeypatch):
    table = {k: dict(v) for k, v in entries().items()}
    table["shorts"] = {**table["shorts"], "respell": {"pt-BR": None}}
    monkeypatch.setattr("aportuguesador.entries", lambda: table)
    assert respell("shorts", "pt-BR") is None


def test_a_word_with_no_entry_and_no_singular_has_no_respelling():
    assert respell("zzyzxs", "pt-BR") is None
    assert respell("zzyzx", "pt-PT") is None


# Assis 2007, 4.2.1.1, p. 152: Brazilian speakers insert [i] before an s that starts a
# consonant cluster. assis2007.json applies that rule to the Priberam respelling, as an inference.
ASSIS = {
    "spa": "ispá", "spray": "isprei", "skate": "isqueite", "staff": "istáfe", "squash": "isquáche",
    "smiley": "ismáili", "strip": "istrípe",
}


@pytest.mark.parametrize("word,expected", sorted(ASSIS.items()))
def test_assis2007_respell_pt_br(word, expected):
    assert respell(word, "pt-BR") == expected
    row = entries()[word]
    assert any(s.startswith("Assis 2007, 4.2.1.1, p. 152") and "inference" in s and s.endswith(".pdf)")
               for s in row["source"])
    assert respell(word, "pt-PT") == PT_PT_BEFORE.get(word, respell(word, "pt-PT"))


PT_PT_BEFORE = {"spa": "sepá", "spray": "sprei", "skate": "squeite", "staff": "stáfe"}


def test_the_mute_vowel_of_the_european_respelling_goes():
    assert respell("spa", "pt-PT") == "sepá"
    assert respell("spa", "pt-BR") == "ispá"


# [su] is a legal onset in Portuguese, so no vowel is inserted: Brazilians say suéter and suíngue.
@pytest.mark.parametrize("word", ["short", "show", "shorts", "stress", "stand", "slide", "spam", "sweater", "swing"])
def test_a_word_outside_the_class_or_with_its_own_pt_br_value_is_unchanged(word):
    own = [json.loads((DATA / f"{n}.json").read_text(encoding="utf-8")).get(word, {}) for n in SOURCES if n != "assis2007"]
    assert not any(word in json.loads((DATA / "assis2007.json").read_text(encoding="utf-8")) for _ in own)
    assert respell(word, "pt-BR") == {"short": "chórte", "show": "chou", "shorts": "chórtes", "stress": None,
                                      "stand": "stânde", "slide": "isláide", "spam": "ispãm",
                                      "sweater": "suétèr", "swing": "suíngue"}[word]


def test_the_assis_rows_change_no_pt_pt_respelling():
    merged = {}
    for name in SOURCES:
        if name == "assis2007":
            continue
        for word, entry in json.loads((DATA / f"{name}.json").read_text(encoding="utf-8")).items():
            merged.setdefault(word, {}).update(entry.get("respell", {}))
    for word, entry in entries().items():
        assert entry["respell"].get("pt-PT") == merged.get(word, {}).get("pt-PT"), word


def test_each_assis_row_is_the_pt_pt_respelling_with_an_initial_vowel():
    rows = json.loads((DATA / "assis2007.json").read_text(encoding="utf-8"))
    assert len(rows) == 17
    for word, row in rows.items():
        pt_pt = entries()[word]["respell"]["pt-PT"]
        assert re.match(r"s[^aeiouhy]", word) and not word.startswith("sh") and pt_pt
        base = "s" + pt_pt[2:] if re.match(r"s[ei][^aeiouáàâãéèêíóôõúü]", pt_pt) else pt_pt
        assert re.match(r"s[^aeiouáàâãéèêíóôõúüy]", base), word
        assert row["respell"] == {"pt-BR": "i" + base}, word
