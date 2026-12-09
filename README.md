# aportuguesador
<!-- agent-hint
covers: what the library gives, install, one quickstart
source: aportuguesador/__init__.py
generated: no
verify: python -c "from aportuguesador import spell; assert spell('maillot','pt-BR')=='maiô'"
see: docs/index.md
-->

`aportuguesador` gives three separate adaptations of a foreign word to Portuguese:

- `spell(word, lang)` gives the form that a source lists as the adaptation of the word, for example `maillot` → `maiô`. For some words the source lists another Portuguese word as the adaptation: `site` → `sítio` and `raffiné` → `requintado`.
- `equivalent(word, lang)` gives a Portuguese word to use in place of the foreign word, for example `airbag` → `almofada de ar`.
- `respell(word, lang)` gives a pronunciation respelling in Portuguese letters, for G2P input, for example `password` → `passuôrde`. A respelling is not a spelling.

Each value comes from a saved source page:

| Source | Words | Values |
|---|---|---|
| ILTEC Portal da Língua Portuguesa, «Dicionário de Estrangeirismos» | 1323 | 338 spellings, 580 equivalents |
| Senado Federal and Ciberdúvidas | 26 | 44 values for 26 words |
| Caldas Aulete | 1 | 1 spelling |
| Priberam | 308 | 308 respellings |
| English Wiktionary | 45 | 53 respellings |
| WikiPron | 76 | 57 respellings |

A word without a value gives `None`. The package has no rules and makes no forms. A respelling of one variety stands in for a variety that has none, unless a source of that variety gives the word another sound.

```python
from aportuguesador import spell, equivalent, respell, respell_text

spell("maillot", "pt-BR")       # 'maiô'
respell("hardware", "pt-PT")    # 'àrduére'
spell("whisky", "pt-PT")        # 'uísque'
equivalent("airbag", "pt-PT")   # 'almofada de ar'
respell("zzyzx", "pt-PT")       # None
respell_text("O software é caro.")  # 'O softuére é caro.'
```

Every value is cited from a saved source page. No native speaker has checked the data.

## Install

```bash
git clone https://github.com/TigreGotico/aportuguesador
cd aportuguesador
uv venv
uv pip install -e .
```

## Documentation

| Page | Contents |
|---|---|
| [docs/index.md](docs/index.md) | Reading order and quickstart |
| [docs/usage.md](docs/usage.md) | The functions, language codes and return values |
| [docs/data.md](docs/data.md) | Data format, fields, sources and how to add an entry |
| [docs/benchmarks.md](docs/benchmarks.md) | The A/B G2P harness and its results |

## Licence

Apache-2.0.
