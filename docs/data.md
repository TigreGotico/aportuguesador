# Data
<!-- agent-hint
covers: the JSON data format, the sources and the entry counts
source: aportuguesador/data/
generated: no
verify: python -c "import json,glob;[print(f,len(json.load(open(f)))) for f in sorted(glob.glob('aportuguesador/data/*.json'))]"
see: docs/usage.md
-->

## Format

Each file in `aportuguesador/data/` holds the values of one source. The key is the foreign word in lower case:

```json
"maillot": {
  "spell": {"pt-PT": "maiô"},
  "respell": {"pt-PT": "màiô"},
  "source": "Priberam DLPO, 'maillot': |màiô|, Ver maiô (priberam_maillot.html)"
}
```

The `spell` and `respell` objects are optional. Their keys are `pt-PT` and `pt-BR`. The `source` field names the saved page in the papers library, `~/Vault/TigreGotico/Papers/Languages/Portuguese/Orthography and Dictionaries/`. When two files hold the same word, `entries()` merges their values and keeps both sources.

## Sources

| File | Source | Words | Values |
|---|---|---|---|
| `priberam.json` | Dicionário Priberam da Língua Portuguesa, the orthoepy between vertical bars | 11 | 11 respellings, 1 spelling |
| `aulete.json` | Dicionário Caldas Aulete digital | 1 | 1 spelling |

Priberam gives no variety label for its orthoepy. The package files these values under `pt-PT`, as `tugaphone` does. The Priberam page for `maillot` refers to `maiô` («Ver maiô»). That value is the `pt-PT` spelling. Caldas Aulete is a Brazilian dictionary, and its page for `maillot` says «pal. francesa aportuguesada em maiô». That value is the `pt-BR` spelling.

## Add an entry

1. Save the source page in the papers library, with an index line.
2. Find the value in the saved file with `grep -F`.
3. Add the entry to the data file of that source. Edit the JSON text by hand.
4. Add a test that asserts the value and names the saved file.

Do not make a value from a rule or from a similar word. No source gives explicit rules for the adaptation of loans, so each value needs its own source.
