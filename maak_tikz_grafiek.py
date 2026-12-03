import re
import math
import sys

def naar_python_en_tikz(voorschrift: str):
    """
    Zet een functievoorschrift zoals 'y = -2x + 4', 'y = x^2 - 1' of 'y = -(x + 2)^2 + 5'
    om naar zowel een Python-functie f(x) als een geldige TikZ-plotexpressie in \\x.
    Ondersteunt ook verticale lijnen zoals 'x = -2'.
    """
    s = voorschrift.strip()
    s = s.strip("$").strip()

    # Controleer op verticale lijn: x = getal
    m_vert = re.fullmatch(r"x\s*=\s*([+-]?\d+(?:[.,]\d+)?(?:/\d+)?)", s, flags=re.IGNORECASE)
    if m_vert:
        val_str = m_vert.group(1).replace(",", ".")
        x_val = float(eval(val_str))
        return ("verticaal", x_val, None)

    # Verwijder 'y =' of 'f(x) =' aan het begin
    s = re.sub(r"^(?:y|f\s*\(\s*x\s*\))\s*=\s*", "", s, flags=re.IGNORECASE)
    s = s.replace(",", ".")

    # Voeg impliciete vermenigvuldiging toe
    s_norm = re.sub(r"(\d)\s*([xX(])", r"\1*\2", s)
    s_norm = re.sub(r"\)\s*([xX\d(])", r")*\1", s_norm)
    s_norm = re.sub(r"([xX])\s*\(", r"\1*(", s_norm)
    s_norm = s_norm.replace("X", "x")

    py_expr = s_norm.replace("^", "**")

    tikz_expr = s_norm.replace("^", "**")
    tikz_expr = re.sub(r"\bx\b", r"(\\x)", tikz_expr)
    tikz_expr = tikz_expr.replace("**", "^")

    def f(x_val):
        return eval(py_expr, {"__builtins__": {}}, {"x": x_val, "sqrt": math.sqrt, "abs": abs})

    _ = f(0.0)
    _ = f(1.0)

    return ("functie", f, tikz_expr)


def bepaal_bereik(kind, obj, x_bereik=None, y_bereik=None):
    """
    Bepaalt een mooi geheel assenbereik (xmin, xmax, ymin, ymax) met minimaal 3 stappen per as.
    """
    if x_bereik is not None:
        xmin, xmax = x_bereik
    else:
        if kind == "verticaal":
            cx = round(obj)
            xmin, xmax = min(-2, cx - 2), max(2, cx + 2)
        else:
            xs = [i * 0.25 for i in range(-24, 25)]
            ys = [obj(x) for x in xs]
            d2 = (ys[2] - 2 * ys[1] + ys[0])
            if abs(d2) > 1e-6:
                idx_top = min(range(1, len(ys) - 1), key=lambda i: abs(ys[i + 1] - ys[i - 1]))
                x_top = round(xs[idx_top])
                xmin, xmax = x_top - 2, x_top + 2
            else:
                xmin, xmax = -2, 3

    xmin = min(xmin, 0)
    xmax = max(xmax, 0)
    while (xmax - xmin) < 4:
        xmin -= 1
        xmax += 1

    if y_bereik is not None:
        ymin, ymax = y_bereik
    else:
        if kind == "verticaal":
            ymin, ymax = -2, 3
        else:
            sample_xs = [xmin + i * 0.25 for i in range(int((xmax - xmin) / 0.25) + 1)]
            sample_ys = [obj(x) for x in sample_xs]
            raw_ymin = math.floor(min(sample_ys + [0]))
            raw_ymax = math.ceil(max(sample_ys + [0]))
            ymin = max(-6, min(-1, raw_ymin))
            ymax = min(7, max(2, raw_ymax))

    ymin = min(ymin, 0)
    ymax = max(ymax, 0)
    while (ymax - ymin) < 4:
        if abs(ymin) <= abs(ymax):
            ymin -= 1
        else:
            ymax += 1

    return int(xmin), int(xmax), int(ymin), int(ymax)


def maak_tikz_grafiek(
    voorschrift: str,
    kleur: str = "blue",
    x_bereik=None,
    y_bereik=None,
    schaal_verhouding: float | None = None,
    doel_breedte_cm: float = 3.45,
    doel_hoogte_cm: float = 3.35,
) -> str:
    """
    Genereert een enkele-regel TikZ-code voor een dominosteen (9.0 x 4.5 cm, vak 4.5 x 4.5 cm).

    Parameters:
    - schaal_verhouding: Optionele verhouding tussen y-schaal en x-schaal (y_schaal / x_schaal).
      * None (standaard): x- en y-as worden onafhankelijk geschaald om het vlak maximaal te vullen.
      * 1.0: gelijke eenheidslengte op x- en y-as (vierkante roosterhokjes, bijv. x=0.55cm, y=0.55cm).
      * 0.5: 1 eenheid op de y-as is half zo groot als 1 eenheid op de x-as (bijv. x=0.60cm, y=0.30cm).
      * 2.0: 1 eenheid op de y-as is twee keer zo groot als 1 eenheid op de x-as.
    """
    kind, obj, tikz_expr = naar_python_en_tikz(voorschrift)
    xmin, xmax, ymin, ymax = bepaal_bereik(kind, obj, x_bereik, y_bereik)

    x_stappen = xmax - xmin
    y_stappen = ymax - ymin

    max_x_schaal = doel_breedte_cm / (x_stappen + 0.8)
    max_y_schaal = doel_hoogte_cm / (y_stappen + 0.8)

    if schaal_verhouding is None:
        x_schaal = round(max_x_schaal, 2)
        y_schaal = round(max_y_schaal, 2)
    else:
        if schaal_verhouding <= 0:
            raise ValueError("schaal_verhouding moet groter zijn dan 0.")
        # Kies de grootste x_schaal waarvoor zowel breedte als hoogte binnen het doelvlak blijft,
        # met y_schaal = schaal_verhouding * x_schaal
        x_schaal = min(max_x_schaal, max_y_schaal / schaal_verhouding)
        y_schaal = x_schaal * schaal_verhouding
        x_schaal = round(x_schaal, 2)
        y_schaal = round(y_schaal, 2)

    x_ticks = ",".join(str(x) for x in range(xmin, xmax + 1) if x != 0)
    y_ticks = ",".join(str(y) for y in range(ymin, ymax + 1) if y != 0)

    delen = [
        f"\\begin{{tikzpicture}}[x={x_schaal}cm, y={y_schaal}cm]",
        f"\\draw[very thin, gray!40, xstep=1, ystep=1] ({xmin},{ymin}) grid ({xmax},{ymax});",
        f"\\draw[->, thick] ({xmin - 0.3},0)--({xmax + 0.45},0) node[right, font=\\footnotesize] {{$x$}};",
        f"\\draw[->, thick] (0,{ymin - 0.3})--(0,{ymax + 0.5}) node[above, font=\\footnotesize] {{$y$}};",
        f"\\foreach \\x in {{{x_ticks}}} \\draw (\\x,0.12)--(\\x,-0.12) node[below, font=\\scriptsize] {{\\x}};",
        f"\\foreach \\y in {{{y_ticks}}} \\draw (0.12,\\y)--(-0.12,\\y) node[left, font=\\scriptsize] {{\\y}};",
    ]

    if kind == "verticaal":
        x_val = obj
        delen.append(f"\\draw[very thick, {kleur}] ({x_val},{ymin})--({x_val},{ymax});")
    else:
        delen.append(f"\\begin{{scope}} \\clip ({xmin},{ymin}) rectangle ({xmax},{ymax});")
        delen.append(
            f"\\draw[very thick, {kleur}, domain={xmin}:{xmax}, samples=60] plot (\\x, {{{tikz_expr}}});"
        )
        delen.append("\\end{scope}")

    delen.append("\\end{tikzpicture}")
    return " ".join(delen)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        formule = sys.argv[1]
        verhouding = float(sys.argv[2]) if len(sys.argv) > 2 else None
        print(maak_tikz_grafiek(formule, schaal_verhouding=verhouding))
    else:
        print("% Vierkante hokjes (1:1 verhouding) bij y = x:")
        print(maak_tikz_grafiek("y = x", kleur="blue", schaal_verhouding=1.0))
        print("\n% Vierkante hokjes (1:1 verhouding) bij y = -2x + 4:")
        print(maak_tikz_grafiek("y = -2x + 4", kleur="red", schaal_verhouding=1.0))
        print("\n% Verhouding 1:2 (y-as half zo groot als x-as) bij y = x^2 - 1:")
        print(maak_tikz_grafiek("y = x^2 - 1", kleur="blue", schaal_verhouding=0.5))
