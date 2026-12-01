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
| `spell(word, lang="pt-PT")` | The adapted spelling that a source attests, or `None` |
| `respell(word, lang="pt-PT")` | The pronunciation respelling, or `None` |
| `respell_text(text, lang="pt-PT")` | The text with each known word replaced by its respelling |
| `entries()` | All entries, merged over the data files |

The lookup ignores letter case. The value of `lang` is `pt-PT` or `pt-BR`, in any letter case. A different value raises `ValueError`.

## Spelling and respelling

The two outputs have different uses:

- A spelling is a word that a dictionary or a vocabulary lists in Portuguese spelling. Use it in text.
- A respelling shows the pronunciation in Portuguese letters, in the style of the Priberam orthoepy. Use it only as input to a G2P engine. Never show it as a spelling.

```python
>>> from aportuguesador import spell, respell
>>> spell("maillot", "pt-BR")
'maiô'
>>> respell("maillot", "pt-PT")
'màiô'
>>> spell("password", "pt-PT") is None
True
>>> respell("password", "pt-PT")
'passuôrde'

```

## No value

A word without a source gives `None`. The package does not guess. A value for one variety is not used for the other variety:

```python
>>> respell("password", "pt-BR") is None
True

```
