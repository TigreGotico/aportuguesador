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
| `spell(word, lang="pt-PT")` | The first form that a source lists as the adaptation, or `None` |
| `spellings(word, lang="pt-PT")` | Every form that a source lists as the adaptation, in source order, or `[]` |
| `equivalent(word, lang="pt-PT")` | A Portuguese word or phrase to use in place of the foreign word, or `None` |
| `respell(word, lang="pt-PT")` | The pronunciation respelling, or `None` |
| `respell_text(text, lang="pt-PT", ambiguous=False)` | The text with each known word replaced by its respelling |
| `entries()` | All entries, merged over the data files |

The lookup ignores letter case. The value of `lang` is `pt-PT`, `pt-BR`, `pt-US-x-calif` (California Azorean) or `pt-US-x-mineiro` (Brazilians in Framingham), in any letter case. A community tag has its own values: a spelling filed under it is not used for `pt-PT` or `pt-BR`. A different value raises `ValueError`.

`respell_text` treats a hyphenated word that is a key as one word and keeps it as written when it has no respelling. No hyphenated key has a respelling today. It respells any other hyphenated word part by part. It leaves a word unchanged when its entry has an `also_native` note: the word is also a native Portuguese or Latin word, as `mister` and `in` are. Pass `ambiguous=True` to respell those words too. `respell` on a single word is not affected.

A word that is not a key, but ends in `s` and has a key as its singular, is a regular plural. `respell` adds `s` to the respelling of the singular, except after `s`, `z` or `x`. `spellings` and `spell` add `s` to each singular form that ends in a vowel and leave out the other forms. `equivalent` gives no value for a plural. The `also_native` note of the singular applies to the plural.

`respell_text` keeps the case of a word. A word in capitals gives a respelling in capitals, and a word with only a capital first letter gives a respelling with a capital first letter. A word with an apostrophe inside, such as `rock'n'roll`, is one word. It is unchanged unless it is a key.

A title (`Mister`, `Mr.`, `Mrs.`, `Miss`, `Sir`, `Lady`, `Dr.`, also in capitals) is kept when a capitalised word follows it within 10 characters, or when a line break follows it. Each capitalised word after the title on the same line is kept too, so a name of several words stays whole. Quotes, `«»` and brackets between the words are skipped. A comma, a full stop, `!`, `?`, `:`, `;` or a line break ends the name. The full stop of a title abbreviation (`Mr.`, `Mrs.`, `Dr.`) does not end it. A full stop after a title that is not an abbreviation (`Lady.`) ends the sentence. Thus `respell_text("O Mister Chips chegou.")` is `'O Mister Chips chegou.'`, `respell_text("Sir Gates")` is `'Sir Gates'`, and `respell_text("Mr. Chips, Software livre")` is `'Mr. Chips, Softuére livre'`.

## Spelling and respelling

The two outputs have different uses:

- A spelling is the form that a source lists as the adaptation of the word. For some words, the source lists another Portuguese word there. Thus `spell("site", "pt-PT")` is `'sítio'`, and `spell("raffiné", "pt-PT")` is `'requintado'`. Check the value against the source before you use it in text.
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

A word without a source gives `None`. The package does not guess. A spelling or an equivalent for one variety is not used for the other variety:

```python
>>> spell("password", "pt-BR") is None
True

```

## A respelling from another variety

A respelling states how a foreign word sounds, and most sources state it for one variety only. When the data has no respelling for `lang`, `respell` gives the respelling of another variety, `pt-PT` first. The G2P engine of `lang` then reads it with the rules of `lang`.

A stand-in is an assumption, not a cited value. The data replaces the assumption for these words only:

- When a source of `lang` gives a different sound and a respelling in the data states that sound, the word has its own respelling for `lang`.
- When a source of `lang` gives a different sound, the data has no respelling for it, and the plain spelling reads at least as near to that sound as the stand-in, the data has `null` for `lang`. `respell` then gives `None`, and the G2P engine reads the plain spelling.

A word keeps the stand-in when no source of `lang` has the word, and also when a source of `lang` gives a different sound but the stand-in reads nearer to that sound than the plain spelling.

A key that ends in `s` can have no respelling in any variety, for example `shorts`, which the data lists only as a word with an equivalent. When the word without its final `s` is a key with a respelling, `respell` gives the plural of that respelling, with the same rule for the `s`. A key with a respelling of its own, or with a `null` for `lang`, keeps its own value.

[Data and sources](data.md) lists the sources and the check.

```python
>>> respell("byte", "pt-BR")       # Priberam, a pt-PT source
'báite'
>>> respell("hobby", "pt-PT")      # Priberam
'óbi'
>>> respell("hobby", "pt-BR")      # en.wiktionary, Brazil /ˈʁɔ.bi/
'róbi'
>>> respell("jazz", "pt-PT")       # Priberam
'jáze'
>>> respell("jazz", "pt-BR") is None   # WikiPron, Brazil d͡ʒ ɛ s
True
>>> respell("Google", "pt-BR")     # en.wiktionary, Brazil /ˈɡu.ɡow/
'gúgou'
>>> respell("Google", "pt-PT") is None   # en.wiktionary, Portugal /ˈɡu.ɡɐl/
True

```

---
[Home](index.md) · [Data →](data.md)
