# aportuguesador: agent guide

`aportuguesador` is a Python package with no dependencies. It looks up attested adapted spellings and pronunciation respellings of foreign words in Portuguese.

The documentation starts at [docs/index.md](docs/index.md).

## Repository map

| Path | Holds |
|---|---|
| `aportuguesador/__init__.py` | `spell`, `spellings`, `equivalent`, `respell`, `respell_text`, `entries` |
| `aportuguesador/data/*.json` | One file for each source, one entry for each word |
| `tests/` | Tests. Each expected value is quoted from its source page |
| `benchmarks/run.py` | The A/B G2P harness, raw word against respelling |
| `docs/` | Documentation |
| `docs/img/` | `plot_*.py` scripts, and the figure `.json` and `.svg` files |

## Setup and tests

```bash
unset VIRTUAL_ENV
uv venv .venv
uv pip install --python .venv/bin/python -e . pytest
.venv/bin/python -m pytest tests
```

## Rules for data

- Add a value only when a saved page in the papers library gives it. Check the value with `grep -F` against the saved file.
- Write the file name of the saved page in the `source` field of the entry.
- Never derive a value from a rule or from a similar word. The one exception is `data/assis2007.json`, which `scripts/assis2007_respell.py` writes and whose rows say that they are an inference.
- Keep a respelling out of `spell`. A respelling is G2P input only.
- Edit the JSON text by hand. Do not load and dump a data file.
