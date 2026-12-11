# aportuguesador documentation
<!-- agent-hint
covers: the reading order of every documentation page
source: docs/
generated: no
see: README.md, AGENTS.md
-->

`aportuguesador` gives attested Portuguese spellings and pronunciation respellings of foreign words. Every value comes from a saved source page. No native speaker has checked the data.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/words-per-source-dark.svg">
  <img alt="Words per data file: portal.json 1323, priberam.json 308, parreira1969.json 144, wikipron.json 69, wiktionary.json 61, adapted.json 26, assis2007.json 19, espindola2014.json 11, aulete.json 1." src="img/words-per-source.svg">
</picture>

`img/plot_sources.py` makes this figure from `aportuguesador/data/*.json`.

## Quickstart

```bash
git clone https://github.com/TigreGotico/aportuguesador
cd aportuguesador
uv venv
uv pip install -e .
```

```python
from aportuguesador import spell, respell, respell_text

print(spell("maillot", "pt-BR"))
print(respell("hardware", "pt-PT"))
print(respell_text("O software é caro."))
```

```text
maiô
àrduére
O softuére é caro.
```

## Pages

| Page | What you get there |
|---|---|
| [usage.md](usage.md) | The functions, the language codes and the return values |
| [data.md](data.md) | The data format, the sources and the rules to add an entry |
| [benchmarks.md](benchmarks.md) | The A/B G2P harness and the gold that it needs |
