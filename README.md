# aportuguesador

`aportuguesador` gives two separate adaptations of a foreign word to Portuguese:

- `spell(word, lang)` gives the adapted spelling that a dictionary attests, for example `maillot` → `maiô`.
- `respell(word, lang)` gives a pronunciation respelling in Portuguese letters, for G2P input, for example `password` → `passuôrde`. A respelling is not a spelling.

Each value comes from a saved dictionary page. A word without a value gives `None`. The package has no rules and makes no forms.

```python
from aportuguesador import spell, respell, respell_text

spell("maillot", "pt-BR")       # 'maiô'
respell("hardware", "pt-PT")    # 'àrduére'
respell("whisky", "pt-PT")      # None
respell_text("O software é caro.")  # 'O softuére é caro.'
```

The documentation starts at [docs/index.md](docs/index.md).

## Licence

Apache-2.0.
