"""BLOG-28 — Figures for the blog post `modelos-de-lenguaje-en-bucle` (looped language models).

Three figures, every number read from the cited papers (none measured here):
  - `apilado-y-en-bucle`: a standard stack of distinct blocks next to a looped model
    (prelude, shared core run r times with the input re-injected, coda). A diagram, no data.
  - `ouro-por-pasadas`: Ouro (Zhu et al., arXiv 2510.25741, v2 and v5 agree), accuracy per
    number of passes T = 1..8. Ouro-1.4B base on MMLU (Table 10) and Ouro-1.4B-Thinking on
    AIME24 (Table 12). Trained with T = 4; T = 5..8 is extrapolation.
  - `que-mejora-el-bucle`: Ouro Sec 6.2 (Fig. 6 right), Mano modular-arithmetic task at
    L = 24: base 2x1 = 7.5, loop 2x6 = 78.0, same-FLOP 12x1 = 34.8. Sec 6.1 (Fig. 6 left):
    looped and plain models both store ~2 bits per parameter.

Run from this directory: python3 make_svgs.py ../../../public/blog/modelos-de-lenguaje-en-bucle
-> writes <name>.svg (es) and <name>.en.svg for each. Pure Python, no dependencies.

The aria-label is the `alt` of the <img> in content/blog/{es,en}/modelos-de-lenguaje-en-bucle.mdx,
word for word: change one, change the other."""
import sys, os

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

TXT = "#bbcabf"; MUTED = "#86948a"; ACC = "#4edea3"; LINE = "#3b3b3e"
WARN = "#fbbf24"; BAD = "#ffb4ab"; BLUE = "#8ab4f8"
FONT = "ui-sans-serif, system-ui, sans-serif"

STYLE = f"""<style>
  text {{ font-family: {FONT}; fill: {TXT}; }}
  .bx {{ fill: none; stroke: {MUTED}; stroke-width: 1; }}
  .bx.m {{ stroke: {ACC}; fill: rgba(78,222,163,0.10); }}
  .bx.w {{ stroke: {WARN}; fill: rgba(251,191,36,0.10); }}
  .bx.b {{ stroke: {BLUE}; fill: rgba(138,180,248,0.10); }}
  .lb {{ font-size: 13px; font-weight: 600; text-anchor: middle; }}
  .sb {{ font-size: 12px; fill: {MUTED}; text-anchor: middle; }}
  .tx {{ font-size: 12px; }}
  .sm {{ font-size: 12px; fill: {MUTED}; }}
  .hd {{ font-size: 11px; fill: {MUTED}; letter-spacing: 0.1em; }}
  .vl {{ font-size: 13px; font-weight: 700; text-anchor: middle; }}
  .m {{ fill: {ACC}; }}
  .w {{ fill: {WARN}; }}
  .b {{ fill: {BLUE}; }}
  .ar {{ fill: none; stroke: {MUTED}; stroke-width: 1.2; marker-end: url(#a); }}
  .ar.m {{ stroke: {ACC}; marker-end: url(#am); }}
  .ar.d {{ stroke: {WARN}; stroke-dasharray: 4 3; marker-end: url(#aw); }}
  .gr {{ stroke: {LINE}; stroke-width: 1; }}
  .ln {{ fill: none; stroke-width: 2.2; }}
</style>"""

DEFS = "<defs>" + "".join(
    f'<marker id="{i}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
    f'<path d="M0,0.5 L7.5,4 L0,7.5 z" fill="{c}"/></marker>'
    for i, c in (("a", MUTED), ("am", ACC), ("aw", WARN))) + "</defs>"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, aria, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img"\n'
            ' aria-label="%s">\n%s\n%s\n%s\n</svg>\n'
            % (w, h, w, h, esc(aria).replace('"', "&quot;"), STYLE, DEFS, "\n".join(body)))


def box(x, y, w, h, cls="", rx=5):
    return '<rect class="bx %s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%d"/>' % (cls, x, y, w, h, rx)


def text(x, y, s, cls="tx", anchor=None):
    a = ' style="text-anchor:%s"' % anchor if anchor else ""
    return '<text class="%s" x="%.1f" y="%.1f"%s>%s</text>' % (cls, x, y, a, esc(s))


def path(d, cls="ar"):
    return '<path class="%s" d="%s"/>' % (cls, d)


def write(name, lang, content):
    suffix = "" if lang == "es" else ".en"
    with open(os.path.join(OUT, f"{name}{suffix}.svg"), "w", encoding="utf-8") as f:
        f.write(content)


# --- 1. apilado-y-en-bucle ------------------------------------------------------------------

L1 = {
    "es": {
        "left": "UN TRANSFORMER DE SIEMPRE",
        "right": "UN MODELO EN BUCLE",
        "block": "bloque %d",
        "tokens": "tokens",
        "next": "siguiente token",
        "pre": ("Preludio", "una vez"),
        "core": ("Núcleo compartido", "los mismos pesos en cada vuelta"),
        "coda": ("Coda", "una vez"),
        "loop": "r vueltas",
        "inject": ("la entrada, otra vez", "en cada vuelta"),
        "lnote": "Cada bloque, sus propios pesos, una sola pasada.",
        "rnote": "Más vueltas, más cálculo, los mismos parámetros.",
        "aria": (
            "Dos columnas. A la izquierda, un transformer de siempre: los tokens entran por abajo y suben por "
            "ocho bloques distintos, cada uno con sus propios pesos y una sola pasada, hasta el siguiente token. "
            "A la derecha, un modelo en bucle: los tokens pasan una vez por el preludio, luego por un núcleo "
            "compartido que se repite r veces con los mismos pesos, con una flecha que vuelve de su salida a su "
            "entrada, y por último una vez por la coda, que da el siguiente token. Una flecha discontinua lleva "
            "la salida del preludio a la entrada del núcleo en cada vuelta. Más vueltas dan más cálculo con los "
            "mismos parámetros."
        ),
    },
    "en": {
        "left": "A STANDARD TRANSFORMER",
        "right": "A LOOPED MODEL",
        "block": "block %d",
        "tokens": "tokens",
        "next": "next token",
        "pre": ("Prelude", "once"),
        "core": ("Shared core", "the same weights on every pass"),
        "coda": ("Coda", "once"),
        "loop": "r passes",
        "inject": ("the input, again", "on every pass"),
        "lnote": "Each block has its own weights and runs once.",
        "rnote": "More passes, more compute, the same parameters.",
        "aria": (
            "Two columns. On the left, a standard transformer: tokens enter at the bottom and rise through eight "
            "distinct blocks, each with its own weights and a single pass, up to the next token. On the right, a "
            "looped model: tokens go once through the prelude, then through a shared core repeated r times with "
            "the same weights, with an arrow from its output back to its input, and finally once through the "
            "coda, which gives the next token. A dashed arrow carries the prelude's output into the core on every "
            "pass. More passes give more compute with the same parameters."
        ),
    },
}


def apilado_y_en_bucle(lang):
    t = L1[lang]
    W, H = 760, 460
    b = [text(40, 28, t["left"], "hd"), text(420, 28, t["right"], "hd")]

    # Left: eight distinct blocks, bottom to top.
    x, w, h, gap = 80, 200, 30, 8
    y0 = 360
    b.append(text(x + w / 2, y0 + 58, t["tokens"], "sb"))
    b.append(path("M%.1f,%.1f L%.1f,%.1f" % (x + w / 2, y0 + 44, x + w / 2, y0 + 34)))
    for i in range(8):
        y = y0 - i * (h + gap)
        b.append(box(x, y, w, h, "b"))
        b.append(text(x + w / 2, y + 20, t["block"] % (i + 1), "lb"))
        if i < 7:
            b.append(path("M%.1f,%.1f L%.1f,%.1f" % (x + w / 2, y - 1, x + w / 2, y - gap + 1)))
    ytop = y0 - 7 * (h + gap)
    b.append(path("M%.1f,%.1f L%.1f,%.1f" % (x + w / 2, ytop - 1, x + w / 2, ytop - 16)))
    b.append(text(x + w / 2, ytop - 22, t["next"], "sb"))
    b.append(text(40, 452, t["lnote"], "sm"))

    # Right: prelude, shared core with a loop, coda.
    rx, rw = 480, 170
    cx = rx + rw / 2
    pre_y, core_y, coda_y = 350, 180, 70
    b.append(text(cx, pre_y + 68, t["tokens"], "sb"))
    b.append(path("M%.1f,%.1f L%.1f,%.1f" % (cx, pre_y + 54, cx, pre_y + 44)))
    b.append(box(rx, pre_y, rw, 40))
    b.append(text(cx, pre_y + 18, t["pre"][0], "lb"))
    b.append(text(cx, pre_y + 33, t["pre"][1], "sb"))
    b.append(path("M%.1f,%.1f L%.1f,%.1f" % (cx, pre_y - 1, cx, core_y + 121)))
    b.append(box(rx, core_y, rw, 120, "m"))
    b.append(text(cx, core_y + 52, t["core"][0], "lb"))
    b.append(text(cx, core_y + 70, t["core"][1], "sb"))
    # Loop arrow on the right side of the core: out at the top, back in at the bottom.
    b.append(path("M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f"
                  % (rx + rw, core_y + 24, rx + rw + 40, core_y + 24, rx + rw + 40, core_y + 96, rx + rw + 2, core_y + 96),
                  "ar m"))
    b.append(text(rx + rw + 36, core_y + 64, t["loop"], "tx m", "start"))
    # Input injection: dashed arrow from the prelude output into the core, on the left side.
    b.append(path("M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f"
                  % (rx, pre_y + 10, rx - 50, pre_y + 10, rx - 50, core_y + 96, rx - 2, core_y + 96), "ar d"))
    b.append(text(rx - 44, core_y + 140, t["inject"][0], "tx w", "end"))
    b.append(text(rx - 44, core_y + 156, t["inject"][1], "tx w", "end"))
    b.append(path("M%.1f,%.1f L%.1f,%.1f" % (cx, core_y - 1, cx, coda_y + 41)))
    b.append(box(rx, coda_y, rw, 40))
    b.append(text(cx, coda_y + 18, t["coda"][0], "lb"))
    b.append(text(cx, coda_y + 33, t["coda"][1], "sb"))
    b.append(path("M%.1f,%.1f L%.1f,%.1f" % (cx, coda_y - 1, cx, coda_y - 16)))
    b.append(text(cx, coda_y - 22, t["next"], "sb"))
    b.append(text(420, 452, t["rnote"], "sm"))
    return svg(W, H, t["aria"], b)


# --- 2. ouro-por-pasadas --------------------------------------------------------------------

MMLU = [41.21, 60.43, 66.71, 67.45, 66.64, 65.77, 65.28, 64.49]   # Ouro-1.4B base, Table 10
AIME = [0.00, 37.33, 62.33, 65.00, 60.67, 50.67, 42.33, 38.67]    # Ouro-1.4B-Thinking, Table 12

L2 = {
    "es": {
        "head": "OURO-1.4B: ACIERTOS SEGÚN EL NÚMERO DE VUELTAS",
        "x": "vueltas del bloque entero",
        "mmlu": "MMLU (modelo base)",
        "aime": "AIME 2024 (versión que razona)",
        "trained": "entrenado con 4",
        "extra": "más vueltas que en el entrenamiento",
        "num": lambda v: f"{v:.1f}".replace(".", ","),
        "aria": (
            "Gráfico de líneas con el porcentaje de aciertos de Ouro-1.4B según el número de vueltas, de 1 a 8. "
            "En MMLU, el modelo base pasa de 41,2 con una vuelta a 60,4 con dos, 66,7 con tres y 67,5 con cuatro, "
            "y luego baja despacio hasta 64,5 con ocho. En AIME 2024, la versión que razona pasa de 0 con una "
            "vuelta a 37,3, 62,3 y 65,0 con cuatro, y luego cae a 60,7, 50,7, 42,3 y 38,7 con ocho. Una línea "
            "vertical marca las cuatro vueltas con las que se entrenó; a su derecha, sombreadas, las vueltas de más."
        ),
    },
    "en": {
        "head": "OURO-1.4B: ACCURACY BY NUMBER OF PASSES",
        "x": "passes through the whole stack",
        "mmlu": "MMLU (base model)",
        "aime": "AIME 2024 (reasoning version)",
        "trained": "trained with 4",
        "extra": "more passes than in training",
        "num": lambda v: f"{v:.1f}",
        "aria": (
            "Line chart of Ouro-1.4B's accuracy by number of passes, from 1 to 8. On MMLU, the base model goes "
            "from 41.2 with one pass to 60.4 with two, 66.7 with three and 67.5 with four, then slowly drops to "
            "64.5 with eight. On AIME 2024, the reasoning version goes from 0 with one pass to 37.3, 62.3 and "
            "65.0 with four, then falls to 60.7, 50.7, 42.3 and 38.7 with eight. A vertical line marks the four "
            "passes it was trained with; to its right, shaded, the extra passes."
        ),
    },
}


def ouro_por_pasadas(lang):
    t = L2[lang]
    W, H = 760, 380
    x0, x1, y0, y1 = 70, 720, 320, 60   # plot box: x0..x1, y1 (top) .. y0 (bottom)
    X = lambda i: x0 + (x1 - x0) * (i - 1) / 7
    Y = lambda v: y0 - (y0 - y1) * v / 80
    b = [text(40, 28, t["head"], "hd")]
    # Extrapolation band from 4.5 to 8.
    xs = X(4) + (X(5) - X(4)) / 2
    b.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="rgba(255,180,171,0.06)"/>'
             % (xs, y1, x1 + 10 - xs, y0 - y1))
    b.append(text(x1 + 4, y1 + 16, t["extra"], "sm", "end"))
    for v in range(0, 81, 20):
        b.append('<line class="gr" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (x0, Y(v), x1 + 10, Y(v)))
        b.append(text(x0 - 10, Y(v) + 4, str(v), "sm", "end"))
    for i in range(1, 9):
        b.append(text(X(i), y0 + 20, str(i), "sm", "middle"))
    b.append(text((x0 + x1) / 2, y0 + 44, t["x"], "sb"))
    b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-dasharray="4 3"/>'
             % (X(4), y1, X(4), y0, WARN))
    b.append(text(X(4) - 6, y0 - 8, t["trained"], "tx w", "end"))
    for series, color, label, ly in ((MMLU, ACC, t["mmlu"], -12), (AIME, BLUE, t["aime"], 20)):
        d = " ".join(("M" if i == 0 else "L") + "%.1f,%.1f" % (X(i + 1), Y(v)) for i, v in enumerate(series))
        b.append('<path class="ln" stroke="%s" d="%s"/>' % (color, d))
        for i, v in enumerate(series):
            b.append('<circle cx="%.1f" cy="%.1f" r="3.5" fill="%s"/>' % (X(i + 1), Y(v), color))
        for i in (0, 3, 7):
            dx, dy, anc = (14, -6, "start") if (i == 0 and series is AIME) else (0, ly, "middle")
            b.append('<text class="tx" x="%.1f" y="%.1f" style="text-anchor:%s;fill:%s">%s</text>'
                     % (X(i + 1) + dx, Y(series[i]) + dy, anc, color, esc(t["num"](series[i]))))
    # Legend.
    b.append('<line x1="430" y1="24" x2="452" y2="24" stroke="%s" stroke-width="2.2"/>' % ACC)
    b.append(text(458, 28, t["mmlu"], "tx"))
    b.append('<line x1="430" y1="44" x2="452" y2="44" stroke="%s" stroke-width="2.2"/>' % BLUE)
    b.append(text(458, 48, t["aime"], "tx"))
    return svg(W, H, t["aria"], b)


# --- 3. que-mejora-el-bucle -----------------------------------------------------------------

L3 = {
    "es": {
        "head1": "LO QUE CABE EN LOS PESOS",
        "head2": "LO QUE SE HACE CON ELLOS",
        "cap": "bits por parámetro",
        "plain": "sin bucle",
        "looped": "en bucle",
        "capnote": ("Biografías sintéticas:", "los dos guardan lo mismo."),
        "mano": "aciertos en aritmética modular, 24 operaciones",
        "bars": [("2 capas", "una vuelta", 7.5, ""), ("2 capas", "seis vueltas", 78.0, "m"),
                 ("12 capas", "una vuelta", 34.8, "b")],
        "manonote1": "Las seis vueltas tienen los parámetros de 2 capas",
        "manonote2": "y el cálculo de 12.",
        "num": lambda v: f"{v:.1f}".replace(".", ",") + " %",
        "two": "≈ 2",
        "aria": (
            "Dos paneles con resultados de Ouro en tareas sintéticas. A la izquierda, lo que cabe en los pesos: "
            "con biografías inventadas, los modelos con bucle y sin él guardan lo mismo, unos 2 bits por "
            "parámetro. A la derecha, lo que se hace con ellos: en aritmética modular con 24 operaciones, un "
            "modelo de 2 capas acierta el 7,5 %; las mismas 2 capas con seis vueltas, el 78,0 %; y un modelo de "
            "12 capas sin bucle, con el mismo cálculo que las seis vueltas, el 34,8 %."
        ),
    },
    "en": {
        "head1": "WHAT FITS IN THE WEIGHTS",
        "head2": "WHAT GETS DONE WITH THEM",
        "cap": "bits per parameter",
        "plain": "no loop",
        "looped": "looped",
        "capnote": ("Synthetic biographies:", "both store the same."),
        "mano": "accuracy on modular arithmetic, 24 operations",
        "bars": [("2 layers", "one pass", 7.5, ""), ("2 layers", "six passes", 78.0, "m"),
                 ("12 layers", "one pass", 34.8, "b")],
        "manonote1": "The six passes have the parameters of 2 layers",
        "manonote2": "and the compute of 12.",
        "num": lambda v: f"{v:.1f}%",
        "two": "≈ 2",
        "aria": (
            "Two panels with Ouro's results on synthetic tasks. On the left, what fits in the weights: with "
            "made-up biographies, looped and plain models store the same, about 2 bits per parameter. On the "
            "right, what gets done with them: on modular arithmetic with 24 operations, a 2-layer model is right "
            "7.5% of the time; the same 2 layers with six passes, 78.0%; and a 12-layer model with no loop, with "
            "the same compute as the six passes, 34.8%."
        ),
    },
}


def que_mejora_el_bucle(lang):
    t = L3[lang]
    W, H = 760, 330
    b = [text(40, 28, t["head1"], "hd"), text(300, 28, t["head2"], "hd")]
    # Left panel: two equal bars at ~2 bits/parameter.
    base, top = 250, 80
    for i, (label, cls) in enumerate(((t["plain"], "b"), (t["looped"], "m"))):
        x = 60 + i * 90
        b.append(box(x, top, 60, base - top, cls, 3))
        b.append(text(x + 30, top - 8, t["two"], "vl"))
        b.append(text(x + 30, base + 18, label, "sb"))
    b.append(text(40, base + 40, t["cap"], "sm"))
    b.append(text(40, base + 58, t["capnote"][0], "sm"))
    b.append(text(40, base + 74, t["capnote"][1], "sm"))
    # Right panel: three bars, accuracy out of 100.
    Y = lambda v: base - (base - top) * v / 100
    for i, (l1, l2, v, cls) in enumerate(t["bars"]):
        x = 320 + i * 140
        b.append(box(x, Y(v), 90, base - Y(v), cls, 3))
        b.append(text(x + 45, Y(v) - 8, t["num"](v), "vl"))
        b.append(text(x + 45, base + 18, l1, "lb"))
        b.append(text(x + 45, base + 34, l2, "sb"))
    b.append('<line class="gr" x1="300" y1="%.1f" x2="740" y2="%.1f"/>' % (base, base))
    b.append(text(320, base + 58, t["mano"], "sm"))
    b.append(text(300, 52, t["manonote1"], "sm"))
    b.append(text(300, 68, t["manonote2"], "sm"))
    return svg(W, H, t["aria"], b)


for lang in ("es", "en"):
    write("apilado-y-en-bucle", lang, apilado_y_en_bucle(lang))
    write("ouro-por-pasadas", lang, ouro_por_pasadas(lang))
    write("que-mejora-el-bucle", lang, que_mejora_el_bucle(lang))
