import csv
import random
import sys


def _maak_voorpagina_latex(pagina_stenen):
    """Genereert de LaTeX-regels voor een voorkant-pagina (maximaal 8 stenen: 4 rijen x 2 kolommen)."""
    regels = []
    for idx, steen in enumerate(pagina_stenen):
        steen_tex = f"\\dominosteen{{{steen['links']}}}{{{steen['rechts']}}}"
        if idx % 2 == 0:
            regels.append(steen_tex + "\\hspace{0.4cm}")
        else:
            regels.append(steen_tex + "\\\\[0.2cm]")
    # Als het aantal stenen op de laatste pagina oneven is, sluit de regel netjes af
    if len(pagina_stenen) % 2 == 1:
        regels.append("\\\\[0.2cm]")
    return "\n".join(regels)


def _maak_achterpagina_latex(pagina_stenen):
    """
    Genereert de LaTeX-regels voor een even achterkant-pagina met hints.
    Bij dubbelzijdig afdrukken (spiegelen over de lange zijde / horizontaal):
    - Linker kolom op de voorkant komt rechts op de achterkant.
    - Rechter kolom op de voorkant komt links op de achterkant.
    - De rechterhelft van een steen op de voorkant (Opgave_of_Eigenschap_A) komt
      op de linkerhelft van diezelfde steen op de achterkant (afgehandeld door \\hintsteen).
    """
    regels = []
    for rij_start in range(0, len(pagina_stenen), 2):
        links_voorkant = pagina_stenen[rij_start]
        rechts_voorkant = pagina_stenen[rij_start + 1] if (rij_start + 1) < len(pagina_stenen) else None

        # Kolommen omdraaien voor dubbelzijdig spiegelen:
        # Links op de achterkant = achterkant van rechts op de voorkant
        if rechts_voorkant is not None:
            achter_links = f"\\hintsteen{{{rechts_voorkant['hint']}}}"
        else:
            # Lege ruimte van exact 9.0cm breed als rechts op de voorkant geen steen staat
            achter_links = "\\begin{minipage}[t][4.65cm][c]{9.0cm}\\end{minipage}"

        # Rechts op de achterkant = achterkant van links op de voorkant
        achter_rechts = f"\\hintsteen{{{links_voorkant['hint']}}}"

        regels.append(achter_links + "\\hspace{0.4cm}")
        regels.append(achter_rechts + "\\\\[0.2cm]")

    return "\n".join(regels)


def genereer_domino(
    csv_bestand,
    template_bestand,
    output_bestand,
    hussel=True,
    include_hints=False,
):
    """
    Leest paren van overeenkomende eigenschappen (en optioneel hints uit kolom 3) uit een CSV-bestand.
    Elke rij bevat: (Opgave_of_Eigenschap_A, Bijbehorende_Eigenschap_B[, Hint, ...]).

    Om een gesloten dominoketen te maken:
    Steen i krijgt:
    - links:  Bijbehorende_Eigenschap_B van rij (i - 1)
    - rechts: Opgave_of_Eigenschap_A van rij i
    - hint:   Hint (kolom 3) van rij i (hoort bij Opgave_of_Eigenschap_A rechts op steen i)

    Als include_hints=True:
    - Oneven pagina's (1, 3, 5, ...) bevatten steeds maximaal 8 dominostenen (2x4).
    - Even pagina's (2, 4, 6, ...) bevatten de bijbehorende hints, gespiegeld zodat ze bij
      dubbelzijdig afdrukken (over de lange zijde) exact achter Opgave_of_Eigenschap_A vallen.
    """
    items = []
    with open(csv_bestand, mode="r", encoding="utf-8") as f:
        reader = csv.reader(f, delimiter=";")
        next(reader, None)  # Sla kopregel over
        for row in reader:
            if len(row) >= 2 and row[0].strip() and row[1].strip():
                opgave_a = row[0].strip()
                antwoord_b = row[1].strip()
                hint = row[2].strip() if len(row) >= 3 else ""
                items.append((opgave_a, antwoord_b, hint))

    if len(items) < 2:
        raise ValueError("Het CSV-bestand moet minimaal 2 geldige rijen bevatten.")

    # Bouw de gesloten dominoketen op
    stenen = []
    n = len(items)
    for i in range(n):
        links = items[(i - 1) % n][1]   # Antwoord dat past bij de vorige steen
        rechts = items[i][0]            # Opgave_of_Eigenschap_A
        hint = items[i][2]              # Hint horend bij Opgave_of_Eigenschap_A
        stenen.append({"links": links, "rechts": rechts, "hint": hint})

    if hussel:
        random.shuffle(stenen)

    # Verdeel de stenen in pagina's van maximaal 8 stenen (2 kolommen x 4 rijen)
    paginas = [stenen[i : i + 8] for i in range(0, len(stenen), 8)]

    latex_paginas = []
    for p_idx, pagina_stenen in enumerate(paginas):
        # Oneven pagina: dominostenen
        latex_paginas.append(_maak_voorpagina_latex(pagina_stenen))

        # Even pagina (indien include_hints=True): hints gespiegeld voor dubbelzijdig printen
        if include_hints:
            latex_paginas.append("\\newpage\n")
            latex_paginas.append(_maak_achterpagina_latex(pagina_stenen))

        # Pagina-einde na elk blad (behalve na de allerlaatste pagina)
        if p_idx < len(paginas) - 1:
            latex_paginas.append("\\newpage\n")

    inhoud = "\n".join(latex_paginas)

    with open(template_bestand, mode="r", encoding="utf-8") as f:
        template = f.read()

    if "%%DOMINO_CONTENT%%" not in template:
        raise ValueError("Placeholder %%DOMINO_CONTENT%% niet gevonden in template.")

    resultaat = template.replace("%%DOMINO_CONTENT%%", inhoud)

    with open(output_bestand, mode="w", encoding="utf-8") as f:
        f.write(resultaat)

    aantal_paginas = len(paginas) * (2 if include_hints else 1)
    print(
        f"Succes! {len(stenen)} dominostenen ({aantal_paginas} pagina's, "
        f"include_hints={include_hints}) geschreven naar '{output_bestand}'."
    )


if __name__ == "__main__":
    csv_in = sys.argv[1] if len(sys.argv) > 1 else "verbanden_1vwo-v8.csv"
    tpl_in = sys.argv[2] if len(sys.argv) > 2 else "template_domino-v4.tex"
    tex_out = sys.argv[3] if len(sys.argv) > 3 else "domino_spel_klaar-v8.tex"
    hints_flag = "--hints" in sys.argv or "-hints" in sys.argv
    genereer_domino(csv_in, tpl_in, tex_out, hussel=True, include_hints=hints_flag)
