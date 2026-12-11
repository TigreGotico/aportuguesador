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

- `spell`: the forms that the source lists as the adaptation, a list for each lang. Some of them are another Portuguese word, such as `site` → `sítio` in the Portal «Adaptação» column. The langs are `pt-PT`, `pt-BR` and the community tags `pt-US-x-calif` and `pt-US-x-mineiro`.
- `equivalent`: Portuguese words to use in place of the foreign word, a list for each lang.
- `respell`: one pronunciation respelling for each lang.
- `also_native`: a note that the word is also a native Portuguese or Latin word. Only `in` and `mister` have it. `respell_text` leaves such a word unchanged unless the call passes `ambiguous=True`. `respell` on a single word ignores the note. `entries()` keeps the note.
- `origin` and `domain`: the language of origin and the subject domain, from the Portal only.
- `source`: a list. Each item names the saved page in the papers library, `~/Vault/TigreGotico/Papers/Languages/Portuguese/Orthography and Dictionaries/`.

All fields except `source` are optional. `entries()` merges the files in the order of `SOURCES`: `portal`, `adapted`, `aulete`, `priberam`, `assis2007`, `wikipron`, `wiktionary`, `parreira1969`, `espindola2014`. When two sources give different forms for one word and lang, the list keeps each form, in that order.

## Sources

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/words-per-source-dark.svg">
  <img alt="Words per data file: portal.json 1323, priberam.json 308, parreira1969.json 144, wikipron.json 69, wiktionary.json 61, adapted.json 26, assis2007.json 17, espindola2014.json 11, aulete.json 1." src="img/words-per-source.svg">
</picture>

`img/plot_sources.py` makes this figure from `aportuguesador/data/*.json`. Every value is cited from a saved page. No native speaker has checked the data.

| File | Source | Words | Values |
|---|---|---|---|
| `portal.json` | ILTEC, Portal da Língua Portuguesa, «Dicionário de Estrangeirismos» (pt-PT) | 1323 | 338 spellings, 580 equivalents for 494 words |
| `adapted.json` | Senado Federal, Manual de Comunicação da Secom, «Estrangeirismo»; Ciberdúvidas da Língua Portuguesa answers | 26 | 44 values for 26 words |
| `aulete.json` | Dicionário Caldas Aulete digital | 1 | 1 spelling |
| `parreira1969.json` | Parreira 1969, list of English loans in the Portuguese of California emigrants (Boletim do Instituto Histórico da Ilha Terceira XXIX-XXXIII, printed pp. 128-134) | 144 | 146 spellings, 137 equivalents, tag `pt-US-x-calif` |
| `espindola2014.json` | Espíndola 2014, MA thesis, University of Brasília, Brazilian emigrants in Framingham, Massachusetts | 11 | 13 spellings, 8 equivalents, tag `pt-US-x-mineiro` |
| `priberam.json` | Dicionário Priberam da Língua Portuguesa, the orthoepy between vertical bars | 308 | 308 respellings |
| `assis2007.json` | Assis 2007, MA thesis, UNESP, adaptation of English loans in Brazilian Portuguese (rule of section 4.2.1.1, p. 152) | 17 | 17 `pt-BR` respellings, each an inference from the rule |
| `wikipron.json` | WikiPron, the list of Portuguese (Brazil) broad transcriptions | 69 | 56 `pt-BR` respellings, 13 `pt-BR` `null` |
| `wiktionary.json` | English Wiktionary, the Portuguese pronunciation section of the entry | 61 | 69 respellings: 61 `pt-BR`, 8 `pt-PT`; 17 `pt-PT` `null` |

### Portal da Língua Portuguesa

The «Dicionário de Estrangeirismos» is a list of foreign words in pt-PT texts. Its ficha técnica says «Organização Sílvia Barbosa Maarten Janssen» and «© ILTEC, 2007-2011». Its terms give «livre acesso» (free access). That is not an open licence. Thus `portal.json` keeps only the facts for each word: the adaptation, the equivalent, the origin language and the domain. It copies no text of the pages. The 1381 rows of the list give 1323 keys, because homographs share one key. The Portal adaptations go under `pt-PT`, and the equivalents also. An equivalent cell with `;` or `,` gives one list item for each part, for example `download` gives `descarregar` and `baixar`.

`scripts/priberam_orthoepy.py` extracts a Priberam respelling from a saved page. When a page has several entries for the word, it takes the entry with «Origem: palavra inglesa» (or another foreign language). For example, «mister 1» |tér| is the native noun and «mister 2» |místèr| is the loan.

### Senado Federal and Ciberdúvidas

Each item of `source` in `adapted.json` names the article and its author, the norm, a quote from the page that attests the pair, and the saved file. A pair that the source gives for both norms goes under `pt-PT` and `pt-BR`. A pt-BR pair goes under `pt-BR` only.

### Priberam and Caldas Aulete

Priberam gives no variety label for its orthoepy. Priberam is a dictionary of the European norm, and it labels the Brazilian items. Thus the package files its unlabelled respellings under `pt-PT`. Caldas Aulete is a Brazilian dictionary, and its page for `maillot` says «pal. francesa aportuguesada em maiô». That value is the `pt-BR` spelling. For `pt-PT`, the two sources do not agree. The Portal gives `maiô` as the adaptation of `maillot`, so the package gives `maiô` as the `pt-PT` spelling. Priberam labels the swimsuit sense of `maiô` «[Brasil]», with «Equivalente no português de Portugal: fato de banho».

### English Wiktionary

A Wiktionary entry prints IPA for each variety, not a respelling. The package writes a respelling in Portuguese letters for a phonemic reading that the entry prints for Brazil. The `pt-BR` rules of `orthography2ipa` read that respelling as the printed reading, without the syllable dots and the secondary stress, and with [ɾ] for a /ʁ/ that ends a syllable. The `source` item quotes the reading and names the revision of the entry.

A sound in parentheses in the printed reading is optional, and the respelling can have it (`ralouím` for Brazil /ˌʁa.lo(w)ˈĩ/ of `Halloween`). The `source` item names the title of the entry. The key `pickup` quotes the entry `pick-up`: the entry `pickup` prints a reading for Portugal only, and the entry `pick-up` gives the same word in another spelling. A key can be one word of an entry of two words: `home` and `office` quote the entry `home office`, and `black` and `friday` quote the entry `Black Friday`. The `source` item then quotes the reading of the full entry, and the respelling gives the part of the key. The entry `home` is a spoken form of `homem`, and the package reads the key as the English word.

A word is in this file only when a person typed the reading of the entry. An entry with a bare `{{pt-IPA}}` template makes its reading from the letters of the word, and that reading is no evidence.

A word gets a `pt-BR` respelling from this source when Priberam gives none, or when the `pt-BR` rules read the Priberam respelling in a way that is not the reading the entry prints for Brazil. For example, Priberam gives |óbi| for `hobby`, and the entry prints Brazil /ˈʁɔ.bi/, so the `pt-BR` respelling is `róbi`.

A word with no Priberam orthoepy also gets a `pt-PT` value. The value is the `pt-BR` respelling or another respelling when the `pt-PT` rules read it as the reading that the entry prints for Portugal. If they do not, or the entry prints no reading for Portugal, the value is `null`, so the `pt-BR` respelling does not stand in. For example, the entry for `Google` prints Portugal /ˈɡu.ɡɐl/, and the `pt-BR` respelling `gúgou` does not give that sound.

### Assis 2007

Assis 2007 describes the adaptation of English loans in Brazilian Portuguese. Section 4.2.1.1, p. 152, says: «quando em inglês há a ocorrência de consoantes não licenciadas em posição de onset silábico no PB, como a fricativa [s] seguida de uma ou duas consoantes pré-vocálicas, a estratégia geral utilizada por falantes brasileiros para adaptar tais grupos consonânticos consiste na inserção da vogal anterior alta [i].» On p. 154 the thesis gives `spam`: «ocorre a inserção de [i] no início da palavra».

`scripts/assis2007_respell.py` applies this rule and writes `assis2007.json`. A word gets a row when all of these are true:

- It starts with `s` and a consonant letter. `sh` is one sound, and `sc` before `e` or `i` is not a cluster, so both stay out.
- It has a `pt-PT` respelling that starts with `s` and a consonant letter, after the mute vowel (see below) goes. A respelling that starts with `s` and a vowel (`suétèr` for `sweater`, `suíngue` for `swing`) has a legal onset in Brazilian Portuguese, and the word gets no row.
- No source gives it a `pt-BR` respelling, a `null` included, or an adapted `pt-BR` spelling. `stress` and `stand` keep their adapted spellings.

The `pt-BR` respelling is the `pt-PT` one with an `i` before the initial `s`: `sprei` gives `isprei`, `squeite` gives `isqueite`, `stáfe` gives `istáfe`. The `pt-PT` respelling `sepá` writes the mute vowel of European Portuguese, and the vowel goes: `ispá`. The script reads an initial `se` or `si` as a mute vowel only when a consonant letter follows it. The word itself starts with `s` and a consonant, so the vowel is no syllable of the word. The source does not print these forms. Each `source` item says that the respelling is an inference from the general rule. A WikiPron or Wiktionary `pt-BR` value has precedence, because `assis2007` is before both in `SOURCES`.

The rows change the onset only. The rest of the European respelling stays as Priberam gives it, also where a Brazilian speaker says it in another way. The vowel quality of `-er` and the final `-e` are two examples.

### WikiPron

WikiPron is a list of the readings in Wiktionary entries. `wikipron_por_latn_bz_broad.tsv` is its list for Brazil. `scripts/wikipron_respell.py` uses it to check each Priberam respelling as a `pt-BR` stand-in. The `pt-BR` rules read the respelling, and the script compares the segments with each reading that the list gives the word. The list has no stress marks, so the stress is not part of the comparison. Thus a value of `wikipron.json`, and a stand-in that the check confirms, can have the stress on another syllable than the Brazilian reading. A word whose entry in `wiktionary.json` quotes the stress has it there.

| Result of the check | Words | `pt-BR` value |
|---|---|---|
| The list has no reading of the word | 63 | none: the Priberam respelling stands in, with no Brazilian source |
| The rules read the Priberam respelling as a reading of the list | 87 | none: the Priberam respelling stands in |
| Another respelling gives a reading of the list | 56 | that respelling |
| No respelling gives a reading of the list, and the rules read the plain spelling at least as near to it | 13 | `null` |
| No respelling gives a reading of the list, and the Priberam respelling is nearer to it than the plain spelling | 47 | none: the Priberam respelling stands in |

The script makes a respelling from the Priberam one with a fixed list of edits. Examples: `èr` to `er` (`blóguèr` to `blóguer`), a final `ing` to `im` (`rânquing` to `rânquim`), `is` before an initial `s` and a consonant (`slôgan` to `islôgan`), and `r` for an initial `h` that Brazil pronounces (`íte` to `ríte` for `hit`). The distance is the edit distance between the segment strings. The `source` item quotes the reading of the list.

The script does not check a word of `wiktionary.json`, a word with `also_native` (`in`, `mister`), or a word whose Wiktionary entry makes the reading from the letters (`bridge`, `exabyte`, `socialite`, `spa`): the entry has no respelling that a person typed, or, for `exabyte`, a typed respelling for the first part only. The 266 words of the table are the remaining Priberam respellings. In the run that made `wikipron.json`, a Priberam respelling stood in for 203 words. The 17 rows of `assis2007.json` replace the stand-in, so the merged data has 186 stand-ins. The test `test_each_priberam_word_has_one_pt_br_state` computes this count. For 116 of those 203 (the 63, the 47 and the 6 words that the script does not check), the stand-in had no confirmation from a Brazilian source. The counts of the table are the output of that run: the script needs the WikiPron list and `orthography2ipa`, and the repo tests do not run it.

### Emigrant communities

The two emigrant sources give spellings for one community each. The package files them under a community tag from `linguatag`, never under `pt-PT` or `pt-BR`. A call with `pt-PT` or `pt-BR` never returns a community spelling, and a call with a community tag never returns a spelling of another variety. The key is the English donor word.

`parreira1969.json` loads every row of the list in the Boletim, printed pp. 128-134. The author says that the spelling «foi elaborada, tanto quanto possível, sobre a pronúncia mais frequente» of the expressions on the Pacific coast, and that it is «de modo nenhum única» (pp. 128-129). Thus each loan is a spelling that follows the most frequent pronunciation, not a standard spelling. The author says that no word of the list is in a dictionary. The `equivalent` is the Portuguese column. A row of a place name (Hollywood, New Bedford, Fresno) has no Portuguese column and no `equivalent`. Where the printed English word is wrong (`bycicle`, `very mach`), the key is the correct English word and the `source` item names the printed form. Where a row gives two loans (`naigão, naitegão`), the list keeps both.

`espindola2014.json` keeps the Portuguese forms that adapt an English word and that have a stated meaning or donor. It leaves out unadapted English (`knife`, `bag`, `small`, `vacuum` as a noun, `clorox`, `windex`, `appointment`). The pages in the `source` items are PDF pages. For `quit`, the thesis prints only the preterite `coitei` («eu coitei (do verbo to quit =abandonar)»), thus the list holds `coitei` and the package does not make an infinitive. The key `department of motor vehicles` holds `moura`, the name of the office in the speech of the community («Moura (Veículos)»). The Brazilian speakers of Framingham mostly come from Minas Gerais, thus the tag is `pt-US-x-mineiro`.

## Add an entry

1. Save the source page in the papers library, with an index line.
2. Find the value in the saved file with `grep -F`.
3. Add the entry to the data file of that source. Edit the JSON text by hand. A new data file also goes in `SOURCES`.
4. Add a test that asserts the value and names the saved file.

Do not make a value from a rule or from a similar word. The only rows that come from a rule are those of `assis2007.json`. A row comes from a general rule that a cited source prints, a script applies the rule, the `source` item marks the row as an inference, and a `pt-BR` value that another source prints has precedence. Every other value needs its own source.

---
[← Usage](usage.md) · [Home](index.md) · [Benchmarks →](benchmarks.md)
