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
"penalty": {
  "spell": {"pt-PT": ["penálti"]},
  "equivalent": {"pt-PT": ["grande penalidade"]},
  "origin": ["inglês"],
  "domain": ["desporto"],
  "source": ["ILTEC Portal da Língua Portuguesa, Dicionário de Estrangeirismos, 'penalty' (portal-estrangeirismos-p.html)"]
}
```

The fields are:

- `spell`: the adapted spellings, a list for each of `pt-PT` and `pt-BR`.
- `equivalent`: Portuguese words to use in place of the foreign word, a list for each lang.
- `respell`: one pronunciation respelling for each lang.
- `also_native`: a note that the word is also a native Portuguese or Latin word. Only `in` and `mister` have it. `respell_text` leaves such a word unchanged unless the call passes `ambiguous=True`. `respell` on a single word ignores the note. `entries()` keeps the note.
- `origin` and `domain`: the language of origin and the subject domain, from the Portal only.
- `source`: a list. Each item names the saved page in the papers library, `~/Vault/TigreGotico/Papers/Languages/Portuguese/Orthography and Dictionaries/`.

All fields except `source` are optional. `entries()` merges the files in the order of `SOURCES`: `portal`, `adapted`, `aulete`, `priberam`. When two sources give different forms for one word and lang, the list keeps each form, in that order.

## Sources

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/words-per-source-dark.svg">
  <img alt="Words per data file: portal.json 1323, priberam.json 308, adapted.json 26, aulete.json 1." src="img/words-per-source.svg">
</picture>

`img/plot_sources.py` makes this figure from `aportuguesador/data/*.json`. Every value is cited from a saved page. No native speaker has checked the data.

| File | Source | Words | Values |
|---|---|---|---|
| `portal.json` | ILTEC, Portal da Língua Portuguesa, «Dicionário de Estrangeirismos» (pt-PT) | 1323 | 338 spellings, 580 equivalents for 494 words |
| `adapted.json` | Senado Federal, Manual de Comunicação da Secom, «Estrangeirismo»; Ciberdúvidas da Língua Portuguesa answers | 26 | 44 values for 26 words |
| `aulete.json` | Dicionário Caldas Aulete digital | 1 | 1 spelling |
| `priberam.json` | Dicionário Priberam da Língua Portuguesa, the orthoepy between vertical bars | 308 | 308 respellings |

### Portal da Língua Portuguesa

The «Dicionário de Estrangeirismos» is a list of foreign words in pt-PT texts. Its ficha técnica says «Organização Sílvia Barbosa Maarten Janssen» and «© ILTEC, 2007-2011». Its terms give «livre acesso» (free access). That is not an open licence. Thus `portal.json` keeps only the facts for each word: the adaptation, the equivalent, the origin language and the domain. It copies no text of the pages. The 1381 rows of the list give 1323 keys, because homographs share one key. The Portal adaptations go under `pt-PT`, and the equivalents also. An equivalent cell with `;` or `,` gives one list item for each part, for example `download` gives `descarregar` and `baixar`.

`scripts/priberam_orthoepy.py` extracts a Priberam respelling from a saved page. When a page has several entries for the word, it takes the entry with «Origem: palavra inglesa» (or another foreign language). For example, «mister 1» |tér| is the native noun and «mister 2» |místèr| is the loan.

### Senado Federal and Ciberdúvidas

Each item of `source` in `adapted.json` names the article and its author, the norm, a quote from the page that attests the pair, and the saved file. A pair that the source gives for both norms goes under `pt-PT` and `pt-BR`. A pt-BR pair goes under `pt-BR` only.

### Priberam and Caldas Aulete

Priberam gives no variety label for its orthoepy. Priberam is a dictionary of the European norm, and it labels the Brazilian items. Thus the package files its unlabelled respellings under `pt-PT`. Caldas Aulete is a Brazilian dictionary, and its page for `maillot` says «pal. francesa aportuguesada em maiô». That value is the `pt-BR` spelling. For `pt-PT`, the two sources do not agree. The Portal gives `maiô` as the adaptation of `maillot`, so the package gives `maiô` as the `pt-PT` spelling. Priberam labels the swimsuit sense of `maiô` «[Brasil]», with «Equivalente no português de Portugal: fato de banho».

## Add an entry

1. Save the source page in the papers library, with an index line.
2. Find the value in the saved file with `grep -F`.
3. Add the entry to the data file of that source. Edit the JSON text by hand. A new data file also goes in `SOURCES`.
4. Add a test that asserts the value and names the saved file.

Do not make a value from a rule or from a similar word. No source gives explicit rules for the adaptation of loans, so each value needs its own source.

---
[← Usage](usage.md) · [Home](index.md) · [Benchmarks →](benchmarks.md)
