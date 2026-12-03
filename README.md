# Domino Generate

Python scripts om wiskunde-domino te genereren.

Een CSV (delimiter ;) heeft 4 kolommen:

  1. Rechterkant van de domino
  2. Linkerkant van de bijbehorende domino
  3. Hint (optioneel)
  4. Steekwoorden (momenteel genegeerd)

Plaatjes kunnen worden ingevoegd in Tikz. Deze kunnen gegenereerd worden met `maak_tikz_grafiek.py`. Bijvoorbeeld:

```bash
python maak_tikz_grafiek.py "y = -2x + 4"
```

Of als python module:

```python
from maak_tikz_grafiek import maak_tikz_grafiek

print(maak_tikz_grafiek("y = -2x + 4", kleur="red", schaal_verhouding=1.0))
```

Vervolgens kan je de LaTeX genereren met `maak_domino.py` door csv, template en uitvoer te specificeren.

```bash
python maak_domino.py verbanden_1vwo-v8.csv template_domino.tex domino_met_hints.tex --hints
```

of als python-module:

```python
from maak_domino import genereer_domino

# Dubbelzijdig afdrukken over lange zijde als je hints gebruikt
genereer_domino("verbanden_1vwo-v8.csv", "template_domino.tex", "domino_met_hints.tex", include_hints=True)
```

Met de optionele `--hints` worden de hints uit kolom C op de achterkant van de kaart gedrukt.

De gegenereerde standalone LaTeX kan worden gecompileerd met bijvoorbeeld [overleaf](https://www.overleaf.com/project/6b1193958391cfa149ab9c56) of `pdflatex`.
