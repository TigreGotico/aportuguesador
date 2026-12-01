# Benchmarks
<!-- agent-hint
covers: the A/B G2P harness, its gold set and its results
source: benchmarks/run.py, benchmarks/build_gold.py, benchmarks/gold_pt_pt.jsonl, benchmarks/results.json
generated: the results table, by benchmarks/run.py
see: docs/data.md
-->

`benchmarks/run.py` transcribes each loan word of the gold set with three G2P engines. It transcribes the raw word (arm A) and the respelling from `respell(word)` (arm B):

- `orthography2ipa`, with `G2P(lang).transcribe`
- `espeak-ng`, with the `pt` voice
- `epitran`, with `por-Latn`

The engines are not dependencies of the package. The script skips an engine that is not installed.

```bash
python benchmarks/run.py
```

The script writes `benchmarks/results.json` and the table below.

## Gold

`benchmarks/gold_pt_pt.jsonl` holds pt-PT rows `{id, word, lang, ipa, source}`. The IPA comes from the Hugging Face dataset `TigreGotico/infopedia-pt-ipa`, file `infopedia_pt_ipa.jsonl`, at revision `e8f7acad51983577baa894b589ca564251aa0979`. Infopédia is a pt-PT dictionary. The `source` field of each row names the dataset and the revision.

The gold words are the dataset words that are also keys of tugaphone `tugaphone/data/loanwords.json` or words in `aportuguesador/data`. `benchmarks/build_gold.py` makes the file again:

```bash
python benchmarks/build_gold.py --loanwords <path to tugaphone/data/loanwords.json>
```

## Metrics

- PER: the segment edit distance divided by the number of gold segments. Stress marks, syllable dots and spaces are removed. Infopédia writes the tap as `r` and the strong rhotic as `ʀ`, so the score folds `r` into `ɾ` and `ʀ` into `ʁ` in all forms. A segment in parentheses in the gold IPA is optional, and the score uses the form without it.
- Stressed vowel: the share of rows where the first vowel after the primary stress mark is the same as in the gold. A gold form with one vowel and no mark is stressed on that vowel. An engine with no stress marks scores only on such forms.
- Word exact: the share of rows where all segments are the same as in the gold.

Arm B exists only for words that have a pt-PT respelling. The table gives arm A on all rows, and arms A and B on the rows with a respelling.

## Results

<!-- results:begin -->
| Engine | Arm | Rows | PER | Stressed vowel | Word exact |
| :--- | :--- | ---: | ---: | ---: | ---: |
| orthography2ipa 7.144.1a2 | A, all rows | 209 | 0.352 | 0.372 | 0.187 |
| orthography2ipa 7.144.1a2 | A, rows with B | 8 | 0.442 | 0.125 | 0.000 |
| orthography2ipa 7.144.1a2 | B, rows with B | 8 | 0.346 | 0.875 | 0.000 |
| espeak-ng 1.52.0 pt | A, all rows | 209 | 0.480 | 0.333 | 0.067 |
| espeak-ng 1.52.0 pt | A, rows with B | 8 | 0.404 | 0.250 | 0.000 |
| espeak-ng 1.52.0 pt | B, rows with B | 8 | 0.577 | 0.750 | 0.000 |
| epitran 1.35.3 por-Latn | A, all rows | 209 | 0.484 | 0.072 | 0.057 |
| epitran 1.35.3 por-Latn | A, rows with B | 8 | 0.481 | 0.000 | 0.000 |
| epitran 1.35.3 por-Latn | B, rows with B | 8 | 0.558 | 0.000 | 0.000 |
<!-- results:end -->
