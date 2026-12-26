"""BLOG-31 — Figures for the blog post `demostraciones-comprobadas-por-maquina`. Diagrams; the only numbers are the
cited ones listed in the MDX header comment.
`portada` is the index card's cover only; it does not appear in the article.
Run from this directory: python3 make_svgs.py ../../../public/blog/demostraciones-comprobadas-por-maquina
-> writes *.svg (es) and *.en.svg. Pure Python, no dependencies. Same style helpers as
scripts/figures/ia-y-problema-de-la-parada/make_svgs.py.

Every figure's aria-label is the `alt` of its <img> in content/blog/{es,en}/demostraciones-comprobadas-por-maquina.mdx,
word for word: change one, change the other."""
import sys, os

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

TXT = "#bbcabf"; MUTED = "#86948a"; ACC = "#4edea3"; GRID = "#2a2a2c"; LINE = "#3b3b3e"
WARN = "#e8a24c"; BAD = "#ffb4ab"; SURF = "#131315"
FONT = "ui-sans-serif, system-ui, sans-serif"

STYLE = f"""<style>
  text {{ font-family: {FONT}; fill: {TXT}; }}
  .bx {{ fill: none; stroke: {MUTED}; stroke-width: 1; }}
  .bx.m {{ stroke: {ACC}; fill: rgba(78,222,163,0.08); }}
  .bx.w {{ stroke: {WARN}; fill: rgba(232,162,76,0.10); }}
  .bx.x {{ stroke: {BAD}; fill: rgba(255,180,171,0.10); }}
  .bx.g {{ stroke: {LINE}; }}
  .bx.d {{ stroke: {MUTED}; stroke-dasharray: 3 3; }}
  .bx.o {{ fill: {SURF}; }}
  .lb {{ font-size: 12px; font-weight: 600; text-anchor: middle; }}
  .sb {{ font-size: 10.5px; fill: {MUTED}; text-anchor: middle; }}
  .tx {{ font-size: 11px; }}
  .hd {{ font-size: 10px; fill: {MUTED}; letter-spacing: 0.1em; }}
  .m {{ fill: {ACC}; }}
  .w {{ fill: {WARN}; }}
  .x {{ fill: {BAD}; }}
  .ln {{ fill: none; stroke: {MUTED}; stroke-width: 1.2; }}
  .ln.m {{ stroke: {ACC}; }}
  .ln.w {{ stroke: {WARN}; }}
  .ln.x {{ stroke: {BAD}; }}
  .ar {{ fill: none; stroke: {MUTED}; stroke-width: 1.2; marker-end: url(#a); }}
  .ar.m {{ stroke: {ACC}; marker-end: url(#am); }}
  .ar.w {{ stroke: {WARN}; marker-end: url(#aw); }}
  .ar.x {{ stroke: {BAD}; marker-end: url(#ax); }}
</style>"""

DEFS = "<defs>" + "".join(
    f'<marker id="{i}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
    f'<path d="M0,0.5 L7.5,4 L0,7.5 z" fill="{c}"/></marker>'
    for i, c in (("a", MUTED), ("am", ACC), ("aw", WARN), ("ax", BAD))) + "</defs>"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, aria, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img"\n'
            ' aria-label="%s">\n%s\n%s\n%s\n</svg>\n'
            % (w, h, w, h, esc(aria).replace('"', "&quot;"), STYLE, DEFS, "\n".join(body)))


def box(x, y, w, h, cls="", rx=6):
    return '<rect class="bx %s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%d"/>' % (cls, x, y, w, h, rx)


def text(x, y, s, cls="tx", anchor=None):
    a = ' style="text-anchor:%s"' % anchor if anchor else ""
    return '<text class="%s" x="%.1f" y="%.1f"%s>%s</text>' % (cls, x, y, a, esc(s))


def lines(x, y, rows, cls="tx", anchor=None, step=14):
    return "\n".join(text(x, y + i * step, r, cls, anchor) for i, r in enumerate(rows))


def labelled(x, y, w, h, title, sub=None, cls=""):
    out = [box(x, y, w, h, cls)]
    tcls = {"m": "lb m", "w": "lb w", "x": "lb x"}.get(cls, "lb")
    if sub:
        out.append(text(x + w / 2, y + h / 2 - 2, title, tcls))
        out.append(text(x + w / 2, y + h / 2 + 12, sub, "sb"))
    else:
        out.append(text(x + w / 2, y + h / 2 + 4, title, tcls))
    return "\n".join(out)


def path(pts, cls="ln"):
    d = "M" + " L".join("%.1f,%.1f" % p for p in pts)
    return '<path class="%s" d="%s"/>' % (cls, d)


def arrow(pts, cls="ar"):
    return path(pts, cls)


def write(name, es_svg, en_svg):
    for suffix, content in ((".svg", es_svg), (".en.svg", en_svg)):
        with open(os.path.join(OUT, name + suffix), "w", encoding="utf-8") as f:
            f.write(content)

# ─── 1. zona-de-confianza ─────────────────────────────────────────────────────────────────────

ARIA_ZONA = {
    True: "A la izquierda, fuera de la zona de confianza, tres cajas que pueden equivocarse: una persona, "
          "una táctica y un modelo de IA. Las tres producen lo mismo, un término de demostración, que cruza "
          "la frontera hacia la derecha. Dentro de la zona de confianza sólo hay una caja, el núcleo, unos "
          "miles de líneas de código que comprueban cada paso. Del núcleo salen dos flechas: acepta, y el "
          "teorema queda demostrado con esos axiomas; o rechaza, y da igual quién lo haya escrito.",
    False: "On the left, outside the trusted zone, three boxes that can be wrong: a person, a tactic and an "
           "AI model. All three produce the same thing, a proof term, which crosses the boundary to the "
           "right. Inside the trusted zone there is only one box, the kernel, a few thousand lines of code "
           "that check every step. Two arrows leave the kernel: it accepts, and the theorem is proved from "
           "those axioms; or it rejects, no matter who wrote the proof.",
}


def fig_zona(es):
    L = {True: dict(out="PUEDEN EQUIVOCARSE", inn="ZONA DE CONFIANZA", src=["Persona", "Táctica", "Modelo de IA"],
                    t="término de", t2="demostración", k="Núcleo", k2="comprueba cada paso", k3="unos miles de líneas",
                    ok="acepta", ok2=["teorema demostrado", "con esos axiomas"],
                    no="rechaza", no2=["da igual quién", "lo haya escrito"]),
         False: dict(out="CAN BE WRONG", inn="TRUSTED ZONE", src=["Person", "Tactic", "AI model"],
                     t="proof", t2="term", k="Kernel", k2="checks every step", k3="a few thousand lines",
                     ok="accepts", ok2=["theorem proved", "from those axioms"],
                     no="rejects", no2=["no matter who", "wrote it"])}[es]
    b = [text(20, 30, L["out"], "hd w", "start")]
    for i, s in enumerate(L["src"]):
        y = 46 + i * 58
        b.append(labelled(20, y, 150, 42, s, None, "w"))
        b.append(path([(172, y + 21), (206, y + 21)]))
    b.append(path([(206, 67), (206, 183)]))
    b.append(arrow([(206, 125), (346, 125)]))
    b.append(text(272, 114, L["t"], "sb"))
    b.append(text(272, 142, L["t2"], "sb"))
    b.append('<rect class="bx" x="322" y="42" width="228" height="166" rx="10" style="stroke:%s;stroke-dasharray:5 4"/>' % ACC)
    b.append(text(436, 30, L["inn"], "hd m", "middle"))
    b.append(box(350, 82, 172, 86, "m"))
    b.append(text(436, 114, L["k"], "lb m"))
    b.append(text(436, 132, L["k2"], "sb"))
    b.append(text(436, 148, L["k3"], "sb"))
    b.append(arrow([(524, 104), (580, 84)], "ar m"))
    b.append(text(588, 78, L["ok"], "lb m", "start"))
    b.append(lines(588, 94, L["ok2"], "sb", "start"))
    b.append(arrow([(524, 146), (580, 166)], "ar x"))
    b.append(text(588, 164, L["no"], "lb x", "start"))
    b.append(lines(588, 180, L["no2"], "sb", "start"))
    return svg(720, 226, ARIA_ZONA[es], b)


# ─── 2. linea-de-tiempo ───────────────────────────────────────────────────────────────────────

ARIA_TIEMPO = {
    True: "Línea de tiempo de 1965 a 2026. Arriba, las tres desconfianzas. En las demostraciones por "
          "ordenador: los cuatro colores, demostrado en 1976 y comprobado en Coq en 2005. En el hardware: el "
          "fallo de división del Pentium, en 1994. En los revisores humanos: la conjetura de Kepler, "
          "demostrada en 1998 y comprobada en 2014. Abajo, los sistemas: Automath en 1967, LCF en 1972, "
          "Mizar en 1973, Coq en 1984, Isabelle en 1986, Lean en 2013 y mathlib en 2017.",
    False: "Timeline from 1965 to 2026. Above, the three sources of distrust. In proofs by computer: the "
           "four colour theorem, proved in 1976 and checked in Coq in 2005. In hardware: the Pentium "
           "division bug, in 1994. In human referees: the Kepler conjecture, proved in 1998 and checked in "
           "2014. Below, the systems: Automath in 1967, LCF in 1972, Mizar in 1973, Coq in 1984, Isabelle "
           "in 1986, Lean in 2013 and mathlib in 2017.",
}


def fig_tiempo(es):
    L = {True: dict(top="LAS DESCONFIANZAS", bot="LOS SISTEMAS",
                    c="Cuatro colores", c0="1976", c1="comprobado, 2005",
                    p="Fallo del Pentium", p0="1994", k="Kepler", k0="1998", k1="comprobada, 2014"),
         False: dict(top="THE DISTRUST", bot="THE SYSTEMS",
                     c="Four colours", c0="1976", c1="checked, 2005",
                     p="Pentium bug", p0="1994", k="Kepler", k0="1998", k1="checked, 2014")}[es]
    X = lambda y: 30 + (y - 1965) * (700 / 61.0)
    b = [text(20, 24, L["top"], "hd w", "start"), text(20, 250, L["bot"], "hd m", "start")]
    base = 178
    b.append(path([(20, base), (740, base)]))
    for y in range(1970, 2021, 10):
        b.append(path([(X(y), base - 4), (X(y), base + 4)]))
        b.append(text(X(y), base - 9, str(y), "sb"))

    def dot(x, y, c):
        return '<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s"/>' % (x, y, c)

    def span(a, z, y, name, la, lz):
        out = [path([(X(a), y), (X(z), y)], "ln w"), dot(X(a), y, WARN), dot(X(z), y, ACC)]
        out.append(text(X(a), y - 11, name, "lb w", "start"))
        out.append(text(X(a), y + 17, la, "sb"))
        out.append(text(X(z), y + 17, lz, "sb"))
        return "\n".join(out)

    b.append(span(1976, 2005, 62, L["c"], L["c0"], L["c1"]))
    b.append(dot(X(1994), 118, BAD))
    b.append(text(X(1994) - 10, 122, L["p"], "lb x", "end"))
    b.append(text(X(1994), 136, L["p0"], "sb"))
    b.append(span(1998, 2014, 118, L["k"], L["k0"], L["k1"]))
    for y, s, d in ((1967, "Automath", 0), (1972, "LCF", 1), (1973, "Mizar", 0), (1984, "Coq", 0),
                    (1986, "Isabelle", 1), (2013, "Lean", 0), (2017, "mathlib", 1)):
        x = X(y)
        ty = base + 24 + d * 22
        b.append(path([(x, base), (x, ty - 11)], "ln m"))
        b.append(dot(x, base, ACC))
        off = {"Mizar": 4, "Coq": 5}.get(s, 0)
        anchor = {"Mizar": "start", "LCF": "start", "Coq": "end"}.get(s, "middle")
        b.append(text(x + off, ty, s + " " + str(y), "tx", anchor))
    return svg(760, 264, ARIA_TIEMPO[es], b)


# ─── 3. cedar ─────────────────────────────────────────────────────────────────────────────────

ARIA_CEDAR = {
    True: "Tres cajas en fila. A la izquierda, las propiedades, como que una prohibición siempre gana a un "
          "permiso. En el centro, el modelo de Cedar escrito en Lean, de 1673 líneas. A la derecha, el "
          "código de producción en Rust, de 15 693 líneas. Entre las propiedades y el modelo hay una línea "
          "continua: está demostrado, para cualquier entrada. Entre el modelo y el código hay una línea "
          "discontinua: se comparan con millones de entradas aleatorias, y coincidir en todas no es una "
          "demostración.",
    False: "Three boxes in a row. On the left, the properties, such as a forbid always overriding a permit. "
           "In the middle, the model of Cedar written in Lean, 1,673 lines long. On the right, the "
           "production code in Rust, 15,693 lines long. Between the properties and the model there is a "
           "solid line: this is proved, for every input. Between the model and the code there is a dashed "
           "line: they are compared on millions of random inputs, and agreeing on all of them is not a "
           "proof.",
}


def fig_cedar(es):
    L = {True: dict(a=("Propiedades", "prohibir gana a permitir"), b=("Modelo en Lean", "1673 líneas"),
                    c=("Código en Rust", "15 693 líneas"), l1="DEMOSTRADO", l1b=["para cualquier", "entrada"],
                    l2="PROBADO", l2b=["con millones de", "entradas aleatorias"]),
         False: dict(a=("Properties", "forbid overrides permit"), b=("Lean model", "1,673 lines"),
                     c=("Rust code", "15,693 lines"), l1="PROVED", l1b=["for every", "input"],
                     l2="TESTED", l2b=["on millions of", "random inputs"])}[es]
    b = [labelled(16, 46, 170, 60, L["a"][0], L["a"][1], "m"),
         labelled(310, 46, 140, 60, L["b"][0], L["b"][1], "m"),
         labelled(594, 46, 150, 60, L["c"][0], L["c"][1], "w")]
    b.append(path([(188, 76), (308, 76)], "ln m"))
    b.append(text(248, 66, L["l1"], "hd m", "middle"))
    b.append(lines(248, 94, L["l1b"], "sb"))
    b.append('<path class="ln w" d="M452,76 L592,76" style="stroke-dasharray:5 5"/>')
    b.append(text(522, 66, L["l2"], "hd w", "middle"))
    b.append(lines(522, 94, L["l2b"], "sb"))
    return svg(760, 136, ARIA_CEDAR[es], b)


# ─── 4. grietas ───────────────────────────────────────────────────────────────────────────────

ARIA_GRIETAS = {
    True: "El camino desde lo que se quiere demostrar hasta la palabra aceptado, en cuatro cajas: la idea en "
          "prosa, el enunciado en Lean, la demostración en Lean y el núcleo, que acepta. Debajo, en rojo, "
          "dónde puede fallar cada tramo. Entre la idea y el enunciado, la grieta 1: el enunciado dice otra "
          "cosa. En la demostración, la grieta 2: atajos como sorry, axiomas añadidos o native_decide. En el "
          "núcleo, la grieta 3: un fallo de programación. Y una línea discontinua une la demostración en "
          "Lean con el artículo en prosa, la grieta 4: el texto puede decir algo que Lean no ha comprobado.",
    False: "The path from what you want to prove to the word accepted, in four boxes: the idea in prose, the "
           "statement in Lean, the proof in Lean and the kernel, which accepts. Below, in red, where each "
           "stretch can fail. Between the idea and the statement, crack 1: the statement says something "
           "else. In the proof, crack 2: shortcuts such as sorry, added axioms or native_decide. In the "
           "kernel, crack 3: a programming bug. And a dashed line joins the proof in Lean to the paper in "
           "prose, crack 4: the text may say something Lean has not checked.",
}


def fig_grietas(es):
    L = {True: dict(b=["Idea en prosa", "Enunciado en Lean", "Demostración", "Núcleo"], ok="aceptado", art="Artículo en prosa",
                    g=[("1", "EL ENUNCIADO", ["dice otra cosa"]), ("2", "LOS ATAJOS", ["sorry, axiomas,", "native_decide"]),
                       ("3", "EL NÚCLEO", ["un fallo de", "programación"]), ("4", "LA TRADUCCIÓN", ["el texto afirma algo", "que Lean no comprobó"])]),
         False: dict(b=["Idea in prose", "Lean statement", "Proof", "Kernel"], ok="accepted", art="Paper in prose",
                     g=[("1", "THE STATEMENT", ["says something else"]), ("2", "THE SHORTCUTS", ["sorry, axioms,", "native_decide"]),
                        ("3", "THE KERNEL", ["a programming", "bug"]), ("4", "THE TRANSLATION", ["the text claims what", "Lean never checked"])])}[es]
    xs = [16, 192, 368, 530]
    ws = [126, 126, 112, 100]
    b = []
    for i in range(4):
        b.append(labelled(xs[i], 120, ws[i], 44, L["b"][i], None, "m" if i == 3 else ""))
        if i < 3:
            b.append(arrow([(xs[i] + ws[i] + 2, 142), (xs[i + 1] - 3, 142)]))
    b.append(arrow([(632, 142), (664, 142)], "ar m"))
    b.append(text(670, 146, L["ok"], "lb m", "start"))
    b.append(labelled(354, 24, 140, 40, L["art"], None, "d"))
    b.append('<path class="ln x" d="M424,66 L424,118" style="stroke-dasharray:5 5"/>')

    def crack(x, y, n, name, rows, tick):
        out = []
        if tick:
            out.append(path([(x, tick), (x, y - 26)], "ln x"))
        out.append('<circle cx="%.1f" cy="%.1f" r="10" fill="%s" stroke="%s"/>' % (x, y - 16, SURF, BAD))
        out.append(text(x, y - 12, n, "lb x"))
        out.append(text(x, y + 12, name, "hd x", "middle"))
        out.append(lines(x, y + 28, rows, "sb"))
        return "\n".join(out)

    b.append(crack(167, 218, *L["g"][0], tick=148))
    b.append(crack(424, 218, *L["g"][1], tick=166))
    b.append(crack(580, 218, *L["g"][2], tick=166))
    n, name, rows = L["g"][3]
    b.append('<circle cx="424" cy="92" r="10" fill="%s" stroke="%s"/>' % (SURF, BAD))
    b.append(text(424, 96, n, "lb x"))
    b.append(text(446, 88, name, "hd x", "start"))
    b.append(text(446, 103, " ".join(rows), "sb", "start"))
    return svg(740, 268, ARIA_GRIETAS[es], b)


# ─── 5. portada (cover only, not in the article) ─────────────────────────────────────────────

ARIA_PORTADA = {
    True: "La igualdad 0 = 1 en grande, con un sello verde encima, inclinado, que dice aceptado.",
    False: "The equation 0 = 1 in large type, with a tilted green stamp over it that says accepted.",
}


def big(x, y, s, size, fill=TXT, weight=600, anchor="middle"):
    return ('<text x="%.1f" y="%.1f" style="font-size:%dpx;font-weight:%d;fill:%s;text-anchor:%s">%s</text>'
            % (x, y, size, weight, fill, anchor, esc(s)))


def fig_portada(es):
    L = {True: dict(s="ACEPTADO", c="theorem absurdo : 0 = 1"),
         False: dict(s="ACCEPTED", c="theorem absurd_result : 0 = 1")}[es]
    b = [box(60, 40, 640, 300, "o", 14)]
    b.append('<text x="96" y="84" style="font-family:ui-monospace,monospace;font-size:20px;fill:%s">%s</text>' % (MUTED, L["c"]))
    b.append(big(380, 218, "0 = 1", 140, TXT, 700))
    b.append('<g transform="rotate(-8 480 276)">'
             '<rect x="330" y="238" width="300" height="76" rx="12" fill="%s" fill-opacity="0.88" stroke="%s" stroke-width="6"/>'
             '<rect x="339" y="247" width="282" height="58" rx="7" fill="none" stroke="%s" stroke-width="2"/>'
             '<text x="480" y="291" style="font-size:42px;font-weight:800;letter-spacing:0.08em;fill:%s;text-anchor:middle">%s</text></g>'
             % (SURF, ACC, ACC, ACC, L["s"]))
    return svg(760, 380, ARIA_PORTADA[es], b)


if __name__ == "__main__":
    write("zona-de-confianza", fig_zona(True), fig_zona(False))
    write("linea-de-tiempo", fig_tiempo(True), fig_tiempo(False))
    write("cedar", fig_cedar(True), fig_cedar(False))
    write("grietas", fig_grietas(True), fig_grietas(False))
    write("portada", fig_portada(True), fig_portada(False))
