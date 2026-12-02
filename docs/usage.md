# Usage
<!-- agent-hint
covers: the public functions and their return values
source: aportuguesador/__init__.py
generated: no
see: docs/data.md
-->

## Functions

| Function | Returns |
|---|---|
| `spell(word, lang="pt-PT")` | The first adapted spelling that a source attests, or `None` |
| `spellings(word, lang="pt-PT")` | All the attested adapted spellings, in source order, or `[]` |
| `equivalent(word, lang="pt-PT")` | A Portuguese word or phrase to use in place of the foreign word, or `None` |
| `respell(word, lang="pt-PT")` | The pronunciation respelling, or `None` |
| `respell_text(text, lang="pt-PT", ambiguous=False)` | The text with each known word replaced by its respelling |
| `entries()` | All entries, merged over the data files |

The lookup ignores letter case. The value of `lang` is `pt-PT` or `pt-BR`, in any letter case. A different value raises `ValueError`.

`respell_text` treats a hyphenated word that is a key as one word and keeps it as written when it has no respelling. No hyphenated key has a respelling today. It respells any other hyphenated word part by part. It leaves a word unchanged when its entry has an `also_native` note: the word is also a native Portuguese or Latin word, as `mister` and `in` are. Pass `ambiguous=True` to respell those words too. `respell` on a single word is not affected.

## Spelling and respelling

The two outputs have different uses:

- A spelling is a word that a dictionary or a vocabulary lists in Portuguese spelling. Use it in text.
- A respelling shows the pronunciation in Portuguese letters, in the style of the Priberam orthoepy. Use it only as input to a G2P engine. Never show it as a spelling.

```python
>>> from aportuguesador import spell, spellings, equivalent, respell
>>> spell("maillot", "pt-BR")
'maiô'
>>> spellings("penalty", "pt-BR")
['pênalti']
>>> equivalent("airbag", "pt-PT")
'almofada de ar'
>>> respell("maillot", "pt-PT")
'màiô'
>>> spell("password", "pt-PT") is None
True
>>> respell("password", "pt-PT")
'passuôrde'

```

An equivalent is a different word, not an adaptation. Thus `spell("airbag", "pt-PT")` is `None`, and `equivalent("airbag", "pt-PT")` is `'almofada de ar'`.

## No value

A word without a source gives `None`. The package does not guess. A value for one variety is not used for the other variety:

```python
>>> respell("password", "pt-BR") is None
True

```

---
[Home](index.md) · [Data →](data.md)
