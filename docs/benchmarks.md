# Benchmarks
<!-- agent-hint
covers: the A/B G2P harness and the gold set it needs
source: benchmarks/run.py, benchmarks/sentences.jsonl
generated: no
see: docs/data.md
-->

`benchmarks/run.py` transcribes each loan word of `benchmarks/sentences.jsonl` with three G2P engines. It transcribes the raw word (A) and the respelling (B):

- `orthography2ipa`, with `G2P(lang).transcribe`
- `espeak-ng`, with the `pt` or `pt-br` voice
- `epitran`, with `por-Latn`

The engines are not dependencies of the package. The script skips an engine that is not installed.

```bash
python benchmarks/run.py --lang pt-PT --out res.jsonl
```

## Gold

The script scores the phoneme error rate (PER) of A and B only against gold rows. Put gold rows in `benchmarks/gold.jsonl`, one row for each sentence id:

```json
{"id": "s08", "word": "password", "lang": "pt-PT", "ipa": "...", "source": "<saved file>"}
```

The IPA of a gold row must come from a saved source, for example a Portal da Língua Portuguesa phonetic entry or a dictionary transcription of the loan. The repository has no gold file. The papers library has no saved IPA transcription for these loans. Without gold, the script prints the transcriptions and no score.
