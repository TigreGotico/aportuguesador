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

Before the score, the script applies these folds to the gold and to each engine output:

- Unicode NFC.
- `g` becomes `ɡ`.
- `ˌ` (secondary stress) is removed.
- Infopédia writes the tap as `r` and the strong rhotic as `ʀ`. `r` becomes `ɾ` and `ʀ` becomes `ʁ`.
- A segment in parentheses in the gold, for example `(ə)` in `ɛɡzɐˈbajt(ə)`, is optional. The score uses the form without it, so an engine that adds a final [ɨ] pays one insertion.
- For PER and word exact, `ˈ`, syllable dots and spaces are also removed.

Some gold rows give two variants separated by a comma, for example router `ˈrutɐr,ˈʀawtɐr`. Each engine output is scored against the variant with the fewest edits, for all metrics.

`build_gold.py` excludes the rows in its `EXCLUDE` list, each with its reason. The blitz row of the dataset copies the transcription of blitzkrieg.

- PER: the segment edit distance divided by the number of gold segments.
- Stressed vowel: the share of rows where the first vowel after the primary stress mark is the same as in the gold. A gold form with one vowel and no mark is stressed on that vowel. An engine with no stress marks scores only on such forms.
- Word exact: the share of rows where all segments are the same as in the gold.

Arm B exists only for words that have a pt-PT respelling: 168 of the 208 rows of the gold set.

On these 168 rows, the respelling increases the stressed-vowel score of every engine that marks stress (orthography2ipa 0.359 to 0.814, espeak-ng 0.329 to 0.701). Epitran has no stress marks for most words.

Word exact decreases in arm B. For orthography2ipa 7.144.1a2, arm B loses 24 exact rows and gains 11. These causes apply:

- Priberam writes a final `-e` that Infopédia does not give: bit is |bíte| → `ˈbitɨ`, and the gold is `ˈbit`. This is the only difference in 19 of the 24 lost rows.
- orthography2ipa 7.144.1a2 drops a vowel with a grave accent, with an `UnmappedGraphemeWarning`: backup is |bècâp| → `bˈkɐp`. 45 of the 168 respellings have a grave vowel. Of the lost rows, kilobit and mister have one.
- The respelling gives a different vowel: chat |chéte| → `ˈʃɛtɨ` and flat |fléte| → `ˈflɛtɨ`, where the gold has [a]. cockpit |coquepite| → `kukɨˈpitɨ` adds a vowel.

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/stressed-vowel-ab-dark.svg">
  <img alt="Stressed-vowel score over 167 rows, of the 168 gold rows that have a respelling, raw word to respelling: orthography2ipa 0.359 to 0.814, espeak-ng 0.329 to 0.701. The epitran score falls, from 0.084 to 0.012." src="img/stressed-vowel-ab.svg">
</picture>

The 168 gold rows have a pt-PT respelling. The stressed-vowel score covers 167 of them, the rows where the gold form has a stressed vowel. The respelling raises the score of two engines. The epitran score falls from 0.084 to 0.012. `img/plot_ab.py` makes this figure from `benchmarks/results.json`.

<!-- results:begin -->
| Engine | Arm | Rows | PER | Stressed vowel | Word exact |
| :--- | :--- | ---: | ---: | ---: | ---: |
| orthography2ipa 7.144.1a2 | A, all rows | 208 | 0.348 | 0.369 | 0.188 |
| orthography2ipa 7.144.1a2 | A, rows with B | 168 | 0.346 | 0.359 | 0.191 |
| orthography2ipa 7.144.1a2 | B, rows with B | 168 | 0.308 | 0.814 | 0.113 |
| espeak-ng 1.52.0 pt | A, all rows | 208 | 0.476 | 0.330 | 0.067 |
| espeak-ng 1.52.0 pt | A, rows with B | 168 | 0.475 | 0.329 | 0.077 |
| espeak-ng 1.52.0 pt | B, rows with B | 168 | 0.477 | 0.701 | 0.036 |
| epitran 1.35.3 por-Latn | A, all rows | 208 | 0.481 | 0.068 | 0.058 |
| epitran 1.35.3 por-Latn | A, rows with B | 168 | 0.484 | 0.084 | 0.066 |
| epitran 1.35.3 por-Latn | B, rows with B | 168 | 0.470 | 0.012 | 0.012 |
<!-- results:end -->

---
[← Data](data.md) · [Home](index.md)
