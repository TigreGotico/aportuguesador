import json
import sys
from pathlib import Path

BENCH = Path(__file__).parent.parent / "benchmarks"
sys.path.insert(0, str(BENCH))
import run  # noqa: E402

SHA = "e8f7acad51983577baa894b589ca564251aa0979"


def test_gold_rows_are_pinned():
    rows = [json.loads(l) for l in open(BENCH / "gold_pt_pt.jsonl", encoding="utf-8")]
    assert len(rows) == 208
    assert "blitz" not in {r["word"] for r in rows}
    assert {r["source"] for r in rows} == {f"TigreGotico/infopedia-pt-ipa@{SHA}"}
    assert len({r["id"] for r in rows}) == len(rows)
    # infopedia_pt_ipa.jsonl at SHA: {"word": "airbag", "ipa": "ɛrˈbɛɡ", ...}
    assert next(r for r in rows if r["word"] == "airbag")["ipa"] == "ɛrˈbɛɡ"


def test_segments_fold_rhotics_and_drop_optional():
    assert run.segs("ɛrˈbɛɡ") == ["ɛ", "ɾ", "b", "ɛ", "ɡ"]
    assert run.segs("ˈpaswɐrd(ə)") == ["p", "a", "s", "w", "ɐ", "ɾ", "d"]
    assert run.segs("ˈʀatu") == run.segs("ˈʁatu")


def test_stressed_vowel():
    assert run.stressed_vowel("ɐɾˈdwaɾɨ") == "a"
    assert run.stressed_vowel("ˈkũkwat") == "ũ"
    assert run.stressed_vowel("pɔst") == "ɔ"
    assert run.stressed_vowel("ɐbɛtu") is None


def test_score():
    s = run.score([("ɛrˈbɛɡ", "ɛrˈbɛɡ"), ("ɐˈiɾbɐɡ", "ɛrˈbɛɡ")])
    # edits: 0 + (ɐ→ɛ, insert i, ɐ→ɛ) = 3 over 10 gold segments
    assert s == {"rows": 2, "per": 0.3, "stressed_vowel_acc": 0.5,
                 "stressed_vowel_rows": 2, "word_exact": 0.5}


def test_router_scores_against_best_variant():
    # infopedia_pt_ipa.jsonl at SHA: {"word": "router", "ipa": "ˈrutɐr,ˈʀawtɐr", ...}
    gold = "ˈrutɐr,ˈʀawtɐr"
    assert run.score([("ˈʁawtɐɾ", gold)])["word_exact"] == 1.0
    s = run.score([("ˈɾutɐɾ", gold)])
    assert s["per"] == 0.0 and s["stressed_vowel_acc"] == 1.0
    # 1 edit (ɐ→a) against ˈrutɐr (5 segments); the other variant needs more
    s = run.score([("ˈɾutaɾ", gold)])
    assert s["per"] == 0.2 and s["stressed_vowel_acc"] == 1.0
