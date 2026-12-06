"""BLOG-29 — Figures for the blog post `cuantizacion-de-llm` (quantizing language models).

Three figures, none with measured data:
  - `formatos-numericos`: how each number format splits its bits (sign, exponent, mantissa or a
    plain integer) and the largest value it holds. IEEE 754 for FP32/FP16; BF16 as defined by
    Google Brain; FP8 E4M3/E5M2 from Micikevicius et al. 2022 (arXiv 2209.05433, max 448 and
    57,344); FP4 E2M1 from the OCP Microscaling spec v1.0 (values 0, 0.5, 1, 1.5, 2, 3, 4, 6).
  - `granularidad`: one scale per tensor, per row (channel) or per group. A diagram, no data.
  - `memoria-70b`: memory of Llama 3.1 70B (70.6e9 parameters) at several precisions, our own
    arithmetic: parameters x bits / 8. 141 GB in BF16, 71 in 8 bits, 40 at 4.5 bits (4 bits +
    a 16-bit scale per group of 32), 22 at 2.5. KV cache for 128K tokens (131,072): 80 layers x
    8 KV heads x 128 dims x 2 (K and V) x 2 bytes = 327,680 B/token -> 42.9 GB in 16 bits,
    21.5 in 8. Reference lines: 24 GB (RTX 4090), 80 GB (H100).

Run from this directory: python3 make_svgs.py ../../../public/blog/cuantizacion-de-llm
-> writes <name>.svg (es) and <name>.en.svg for each. Pure Python, no dependencies.

The aria-label is the `alt` of the <img> in content/blog/{es,en}/cuantizacion-de-llm.mdx,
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
  .lb {{ font-size: 13px; font-weight: 600; }}
  .sb {{ font-size: 12px; fill: {MUTED}; }}
  .tx {{ font-size: 12px; }}
  .sm {{ font-size: 12px; fill: {MUTED}; }}
  .hd {{ font-size: 11px; fill: {MUTED}; letter-spacing: 0.1em; }}
  .vl {{ font-size: 12px; font-weight: 700; }}
  .gr {{ stroke: {LINE}; stroke-width: 1; }}
</style>"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, aria, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img"\n'
            ' aria-label="%s">\n%s\n%s\n</svg>\n'
            % (w, h, w, h, esc(aria).replace('"', "&quot;"), STYLE, "\n".join(body)))


def text(x, y, s, cls="tx", anchor=None, fill=None):
    style = []
    if anchor:
        style.append("text-anchor:%s" % anchor)
    if fill:
        style.append("fill:%s" % fill)
    st = ' style="%s"' % ";".join(style) if style else ""
    return '<text class="%s" x="%.1f" y="%.1f"%s>%s</text>' % (cls, x, y, st, esc(s))


def rect(x, y, w, h, fill, stroke=None, opacity=1.0, rx=2):
    s = ' stroke="%s" stroke-width="1"' % stroke if stroke else ""
    return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%d" fill="%s" fill-opacity="%.2f"%s/>'
            % (x, y, w, h, rx, fill, opacity, s))


def write(name, lang, content):
    suffix = "" if lang == "es" else ".en"
    with open(os.path.join(OUT, f"{name}{suffix}.svg"), "w", encoding="utf-8") as f:
        f.write(content)


# --- 1. formatos-numericos ------------------------------------------------------------------

# (name, sign, exponent, mantissa, integer bits, max label es, max label en)
FORMATS = [
    ("FP32", 1, 8, 23, 0, "±3,4 · 10³⁸", "±3.4 · 10³⁸"),
    ("BF16", 1, 8, 7, 0, "±3,4 · 10³⁸", "±3.4 · 10³⁸"),
    ("FP16", 1, 5, 10, 0, "±65 504", "±65,504"),
    ("FP8 E5M2", 1, 5, 2, 0, "±57 344", "±57,344"),
    ("FP8 E4M3", 1, 4, 3, 0, "±448", "±448"),
    ("INT8", 0, 0, 0, 8, "−128 … 127", "−128 … 127"),
    ("FP4 E2M1", 1, 2, 1, 0, "±6", "±6"),
    ("INT4", 0, 0, 0, 4, "−8 … 7", "−8 … 7"),
]

L1 = {
    "es": {
        "head": "CÓMO REPARTE SUS BITS CADA FORMATO",
        "max": "valor máximo",
        "legend": [("signo", BAD), ("exponente: el rango", BLUE), ("mantisa: la precisión", ACC),
                   ("entero, con signo", WARN)],
        "aria": (
            "Ocho filas, una por formato, con un recuadro por bit. FP32 tiene 1 bit de signo, 8 de exponente y "
            "23 de mantisa, y llega a 3,4 por 10 elevado a 38. BF16 tiene 1, 8 y 7: el mismo rango con mucha "
            "menos precisión. FP16 tiene 1, 5 y 10, y llega a 65 504. FP8 E5M2 tiene 1, 5 y 2, y llega a 57 344; "
            "FP8 E4M3, 1, 4 y 3, y llega a 448. INT8 son 8 bits de entero con signo, de menos 128 a 127. FP4 E2M1 "
            "tiene 1, 2 y 1, y llega a 6. INT4 son 4 bits de entero, de menos 8 a 7. El exponente da el rango y "
            "la mantisa, la precisión."
        ),
    },
    "en": {
        "head": "HOW EACH FORMAT SPENDS ITS BITS",
        "max": "largest value",
        "legend": [("sign", BAD), ("exponent: the range", BLUE), ("mantissa: the precision", ACC),
                   ("signed integer", WARN)],
        "aria": (
            "Eight rows, one per format, with one box per bit. FP32 has 1 sign bit, 8 exponent bits and 23 "
            "mantissa bits, and reaches 3.4 times 10 to the 38. BF16 has 1, 8 and 7: the same range with far less "
            "precision. FP16 has 1, 5 and 10, and reaches 65,504. FP8 E5M2 has 1, 5 and 2, and reaches 57,344; "
            "FP8 E4M3, 1, 4 and 3, and reaches 448. INT8 is 8 bits of signed integer, from minus 128 to 127. FP4 "
            "E2M1 has 1, 2 and 1, and reaches 6. INT4 is 4 bits of integer, from minus 8 to 7. The exponent sets "
            "the range and the mantissa the precision."
        ),
    },
}


def formatos_numericos(lang):
    t = L1[lang]
    W, H = 760, 330
    x0, cell, gap, rowh, y0 = 110, 14, 2, 30, 64
    b = [text(40, 28, t["head"], "hd"), text(720, 52, t["max"], "sm", "end")]
    for r, (name, s, e, m, i, mx_es, mx_en) in enumerate(FORMATS):
        y = y0 + r * rowh
        b.append(text(40, y + 15, name, "lb"))
        x = x0
        for count, color in ((s, BAD), (e, BLUE), (m, ACC), (i, WARN)):
            for _ in range(count):
                b.append(rect(x, y + 2, cell, 18, color, color, 0.35))
                x += cell + gap
        b.append(text(720, y + 15, mx_es if lang == "es" else mx_en, "vl", "end"))
    ly = y0 + len(FORMATS) * rowh + 14
    lx = 40
    for label, color in t["legend"]:
        b.append(rect(lx, ly - 11, 14, 14, color, color, 0.35))
        b.append(text(lx + 20, ly, label, "sm"))
        lx += 26 + len(label) * 6.6
    return svg(W, H, t["aria"], b)


# --- 2. granularidad ------------------------------------------------------------------------

L2 = {
    "es": {
        "head": "DÓNDE SE PONE CADA ESCALA",
        "panels": [("Por tensor", "una escala para toda la matriz"),
                   ("Por canal", "una escala por fila"),
                   ("Por grupo", "una escala cada pocos pesos seguidos")],
        "note": "Cada color es una escala distinta. Más escalas: más precisión y más bits de metadatos.",
        "aria": (
            "Tres matrices iguales de 8 filas por 16 columnas, coloreadas según qué pesos comparten escala. En la "
            "primera, por tensor, toda la matriz tiene un solo color: una escala para todo. En la segunda, por "
            "canal, cada fila tiene su color: una escala por fila. En la tercera, por grupo, cada fila está "
            "partida en cuatro tramos de cuatro pesos, cada uno con su color: una escala cada pocos pesos "
            "seguidos. Más escalas dan más precisión y cuestan más bits de metadatos."
        ),
    },
    "en": {
        "head": "WHERE EACH SCALE GOES",
        "panels": [("Per tensor", "one scale for the whole matrix"),
                   ("Per channel", "one scale per row"),
                   ("Per group", "one scale every few weights in a row")],
        "note": "Each colour is a different scale. More scales: more precision and more bits of metadata.",
        "aria": (
            "Three identical matrices of 8 rows by 16 columns, coloured by which weights share a scale. In the "
            "first, per tensor, the whole matrix has one colour: one scale for everything. In the second, per "
            "channel, each row has its own colour: one scale per row. In the third, per group, each row is split "
            "into four runs of four weights, each with its own colour: one scale every few weights in a row. More "
            "scales give more precision and cost more bits of metadata."
        ),
    },
}

PALETTE = [ACC, BLUE, WARN, BAD]


def granularidad(lang):
    t = L2[lang]
    W, H = 760, 300
    rows, cols, c, g = 8, 16, 12, 2
    pw = cols * (c + g)
    b = [text(40, 28, t["head"], "hd")]
    for p, (title, sub) in enumerate(t["panels"]):
        px, py = 40 + p * 245, 56
        for r in range(rows):
            for k in range(cols):
                if p == 0:
                    color, op = ACC, 0.45
                elif p == 1:
                    color, op = PALETTE[r % 4], 0.25 + 0.06 * (r // 4) * 2
                else:
                    color, op = PALETTE[(r + k // 4) % 4], 0.25 + 0.12 * ((k // 4) % 2)
                b.append(rect(px + k * (c + g), py + r * (c + g), c, c, color, None, op, 1))
        b.append(text(px, py + rows * (c + g) + 24, title, "lb"))
        b.append(text(px, py + rows * (c + g) + 42, sub, "sm"))
    b.append(text(40, 270, t["note"], "sm"))
    return svg(W, H, t["aria"], b)


# --- 3. memoria-70b -------------------------------------------------------------------------

BARS = [  # (es label, en label, GB, kind)
    ("pesos en BF16 (16 bits)", "weights in BF16 (16 bits)", 141.2, "w"),
    ("pesos en 8 bits", "weights in 8 bits", 70.6, "w"),
    ("pesos en 4,5 bits", "weights in 4.5 bits", 39.7, "w"),
    ("pesos en 2,5 bits", "weights in 2.5 bits", 22.1, "w"),
    ("caché KV de 128 000 tokens, 16 bits", "KV cache for 128,000 tokens, 16 bits", 42.9, "kv"),
    ("caché KV de 128 000 tokens, 8 bits", "KV cache for 128,000 tokens, 8 bits", 21.5, "kv"),
]

L3 = {
    "es": {
        "head": "LLAMA 3.1 70B: CUÁNTA MEMORIA OCUPA",
        "num": lambda v: ("%.0f GB" % v),
        "refs": [(24, "24 GB, una tarjeta de consumo"), (80, "80 GB, una H100")],
        "axis": "gigabytes",
        "aria": (
            "Barras horizontales con la memoria de Llama 3.1 70B, de 70 600 millones de parámetros. Los pesos "
            "ocupan 141 GB en BF16, 71 en 8 bits, 40 en 4,5 bits y 22 en 2,5 bits. La caché KV de 128 000 tokens "
            "ocupa 43 GB en 16 bits y 21 en 8. Dos líneas verticales marcan 24 GB, la memoria de una tarjeta de "
            "consumo, y 80 GB, la de una H100: en 16 bits los pesos no caben ni en la segunda, y en 4,5 bits caben "
            "en ella con sitio para la caché."
        ),
    },
    "en": {
        "head": "LLAMA 3.1 70B: HOW MUCH MEMORY IT TAKES",
        "num": lambda v: ("%.0f GB" % v),
        "refs": [(24, "24 GB, a consumer card"), (80, "80 GB, an H100")],
        "axis": "gigabytes",
        "aria": (
            "Horizontal bars with the memory of Llama 3.1 70B, which has 70.6 billion parameters. The weights take "
            "141 GB in BF16, 71 in 8 bits, 40 in 4.5 bits and 22 in 2.5 bits. The KV cache for 128,000 tokens takes "
            "43 GB in 16 bits and 21 in 8. Two vertical lines mark 24 GB, the memory of a consumer card, and 80 GB, "
            "an H100's: in 16 bits the weights do not fit even in the second, and in 4.5 bits they fit in it with "
            "room for the cache."
        ),
    },
}


def memoria_70b(lang):
    t = L3[lang]
    W, H = 760, 340
    x0, x1, y0, bh, pitch = 250, 700, 76, 22, 36
    X = lambda v: x0 + (x1 - x0) * v / 150
    b = [text(40, 28, t["head"], "hd")]
    ybot = y0 + len(BARS) * pitch
    for v in range(0, 151, 25):
        b.append('<line class="gr" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (X(v), y0 - 8, X(v), ybot - 8))
        b.append(text(X(v), ybot + 8, str(v), "sm", "middle"))
    b.append(text((x0 + x1) / 2, ybot + 28, t["axis"], "sb", "middle"))
    # Reference lines first, so bars and value labels sit on top of them. The first label hangs
    # to the left of its line and the second to the right, so the two never collide.
    for i, (v, label) in enumerate(t["refs"]):
        b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-dasharray="4 3"/>'
                 % (X(v), y0 - 18, X(v), ybot - 8, WARN))
        if i == 0:
            b.append(text(X(v) - 4, y0 - 22, label, "sm", "end", WARN))
        else:
            b.append(text(X(v) + 4, y0 - 22, label, "sm", "start", WARN))
    for i, (es, en, gb, kind) in enumerate(BARS):
        y = y0 + i * pitch
        color = ACC if kind == "w" else BLUE
        b.append(text(x0 - 10, y + 15, es if lang == "es" else en, "tx", "end"))
        b.append(rect(x0, y, X(gb) - x0, bh, color, color, 0.35))
        b.append(text(X(gb) + 6, y + 15, t["num"](gb), "vl"))
    return svg(W, H, t["aria"], b)


for lang in ("es", "en"):
    write("formatos-numericos", lang, formatos_numericos(lang))
    write("granularidad", lang, granularidad(lang))
    write("memoria-70b", lang, memoria_70b(lang))
