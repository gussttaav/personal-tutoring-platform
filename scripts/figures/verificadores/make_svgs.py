"""BLOG-30 — Figures for the blog post `verificadores` (code verifiers, pass@k, pass^k).

Run from this directory: python3 make_svgs.py ../../../public/blog/verificadores
-> writes <name>.svg (es) and <name>.en.svg for each, and prints every computed number the body
quotes. Pure Python, no dependencies.

Two kinds of numbers, never mixed in one figure:
  - cited:    HumanEval/58 and the wrong solution ChatGPT wrote for it (EvalPlus, Liu et al. 2023,
              figure 1; the four asserts are the dataset's `test` field, copied from
              openai/openai_humaneval); greedy pass@1 on HumanEval and HumanEval+ for seven models
              (EvalPlus, table 3), copied below as EVALPLUS; the SWE-bench task anatomy
              (Jimenez et al. 2023, section 2) and the git-history leak (SWE-bench issue #465).
  - computed: pass@k and pass^k for a problem solved with probability p, and the expected value
              of the naive estimator 1-(1-c/n)^k against the true pass@k, exactly, by summing over
              the binomial distribution of c. No sampling.

The order the wrong `common` returns is CPython's set iteration order: small ints hash to
themselves and land in slot n mod 8 of an 8-slot table; checked with python3 3.14
(set([1, 6, 8]) -> [8, 1, 6]). The figure says "CPython" for that reason.

The aria-label is the `alt` of the <img> in content/blog/{es,en}/verificadores.mdx, word for word:
change one, change the other."""
import math, os, sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

TXT = "#bbcabf"; MUTED = "#86948a"; ACC = "#4edea3"; GRID = "#2a2a2c"; LINE = "#3b3b3e"
WARN = "#e8a24c"; BAD = "#ffb4ab"; BLUE = "#6fb1e8"
FONT = "ui-sans-serif, system-ui, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, monospace"

STYLE = f"""<style>
  text {{ font-family: {FONT}; fill: {TXT}; }}
  .bx {{ fill: none; stroke: {LINE}; stroke-width: 1; }}
  .bx.m {{ stroke: {ACC}; fill: rgba(78,222,163,0.08); }}
  .bx.w {{ stroke: {WARN}; fill: rgba(232,162,76,0.08); }}
  .bx.x {{ stroke: {BAD}; fill: rgba(255,180,171,0.08); }}
  .lb {{ font-size: 12px; font-weight: 600; }}
  .tx {{ font-size: 11px; }}
  .tx.d {{ fill: {MUTED}; }}
  .mo {{ font-family: {MONO}; font-size: 11px; }}
  .tk {{ font-size: 10.5px; fill: {MUTED}; }}
  .hd {{ font-size: 10px; fill: {MUTED}; letter-spacing: 0.1em; }}
  .big {{ font-size: 13px; font-weight: 600; }}
  .gr {{ stroke: {GRID}; stroke-width: 1; }}
  .ax {{ stroke: {MUTED}; stroke-width: 1; }}
  .cv {{ fill: none; stroke-width: 2; stroke-linejoin: round; }}
  .cv.d {{ stroke-dasharray: 5 4; }}
  .ar {{ stroke: {MUTED}; stroke-width: 1; fill: none; }}
</style>"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, aria, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img"\n'
            ' aria-label="%s">\n%s\n%s\n</svg>\n'
            % (w, h, w, h, esc(aria).replace('"', "&quot;"), STYLE, "\n".join(body)))


def text(x, y, s, cls="tx", anchor=None, fill=None, weight=None):
    st = []
    if anchor:
        st.append("text-anchor:%s" % anchor)
    if fill:
        st.append("fill:%s" % fill)
    if weight:
        st.append("font-weight:%s" % weight)
    a = ' style="%s"' % ";".join(st) if st else ""
    return '<text class="%s" x="%.1f" y="%.1f"%s>%s</text>' % (cls, x, y, a, esc(s))


def line(x1, y1, x2, y2, cls="gr", stroke=None, width=None):
    st = []
    if stroke:
        st.append("stroke:%s" % stroke)
    if width:
        st.append("stroke-width:%s" % width)
    a = ' style="%s"' % ";".join(st) if st else ""
    return '<line class="%s" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"%s/>' % (cls, x1, y1, x2, y2, a)


def box(x, y, w, h, kind=""):
    return '<rect class="bx %s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4"/>' % (kind, x, y, w, h)


def arrow(x1, y1, x2, y2):
    a = math.atan2(y2 - y1, x2 - x1)
    h1 = (x2 - 7 * math.cos(a - 0.4), y2 - 7 * math.sin(a - 0.4))
    h2 = (x2 - 7 * math.cos(a + 0.4), y2 - 7 * math.sin(a + 0.4))
    return ('<path class="ar" d="M%.1f,%.1f L%.1f,%.1f M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f"/>'
            % (x1, y1, x2, y2, h1[0], h1[1], x2, y2, h2[0], h2[1]))


def num(v, es, d=1):
    s = "%.*f" % (d, v)
    return s.replace(".", ",") if es else s


def pct(v, es, d=1):
    return (num(v, es, d) + " %") if es else (num(v, es, d) + "%")


def write(name, lang, content):
    suffix = "" if lang == "es" else ".en"
    with open(os.path.join(OUT, f"{name}{suffix}.svg"), "w", encoding="utf-8") as f:
        f.write(content)


# ─── cited: HumanEval/58 and ChatGPT's wrong solution (EvalPlus, figure 1) ───────────────────────

def common_wrong(l1, l2):
    common_elements = list(set(l1).intersection(set(l2)))
    common_elements.sort()
    return list(set(common_elements))


HE58_TESTS = [
    (([1, 4, 3, 34, 653, 2, 5], [5, 7, 1, 5, 9, 653, 121]), [1, 5, 653]),
    (([5, 3, 2, 8], [3, 2]), [2, 3]),
    (([4, 3, 2, 8], [3, 2, 4]), [2, 3, 4]),
    (([4, 3, 2, 8], []), []),
]
PLUS_INPUT = ([6, 8, 1], [6, 8, 1])


def lst(xs):
    return "[" + ", ".join(str(x) for x in xs) + "]"


def fig_la_funcion_que_no_ordena(es):
    b = []
    for args, want in HE58_TESTS:
        assert common_wrong(*args) == want  # the four original asserts pass (CPython)
    got = common_wrong(*PLUS_INPUT)
    assert got == [8, 1, 6], got
    # left: the tests
    x0, y0, bw = 20, 50, 470
    b.append(text(x0, 18, "LAS CUATRO PRUEBAS DE HUMANEVAL" if es else "HUMANEVAL'S FOUR TESTS", "hd"))
    b.append(text(x0 + 10, 40, "common(l1, l2)", "tx", fill=MUTED))
    b.append(text(x0 + 362, 40, "devuelve" if es else "returns", "tx", fill=MUTED))
    y = y0
    for args, want in HE58_TESTS:
        b.append(box(x0, y, bw, 30, "m"))
        b.append(text(x0 + 10, y + 19, "%s, %s" % (lst(args[0]), lst(args[1])), "mo"))
        b.append(text(x0 + 362, y + 19, lst(common_wrong(*args)), "mo", fill=ACC))
        y += 38
    b.append(text(x0, y + 16, "UNA ENTRADA DE HUMANEVAL+" if es else "AN INPUT FROM HUMANEVAL+", "hd"))
    y += 26
    b.append(box(x0, y, bw, 30, "x"))
    b.append(text(x0 + 10, y + 19, "%s, %s" % (lst(PLUS_INPUT[0]), lst(PLUS_INPUT[1])), "mo"))
    b.append(text(x0 + 362, y + 19, lst(got), "mo", fill=BAD))
    b.append(text(x0 + 10, y + 50, ("esperaba [1, 6, 8]: la función devuelve los elementos sin ordenar" if es
                                    else "expected [1, 6, 8]: the function returns the elements unsorted"),
                  "tx", fill=BAD))
    # right: CPython's 8-slot table
    rx = 516
    b.append(text(rx, 18, "DÓNDE GUARDA CPYTHON UN SET" if es else "WHERE CPYTHON STORES A SET", "hd"))
    b.append(text(rx, 40, ("un entero pequeño va a la" if es else "a small integer goes to"), "tx", fill=MUTED))
    b.append(text(rx, 55, ("casilla n mod 8, y el set se" if es else "slot n mod 8, and the set is"), "tx", fill=MUTED))
    b.append(text(rx, 70, ("recorre por orden de casilla" if es else "read in slot order"), "tx", fill=MUTED))
    cw = 27
    for k, (vals, kind, colr) in enumerate((([2, 3, 4], "m", ACC), ([1, 6, 8], "x", BAD))):
        yy = 100 + k * 92
        b.append(text(rx, yy - 6, "{%s}" % ", ".join(str(v) for v in vals), "mo"))
        slots = {v % 8: v for v in vals}
        for s_ in range(8):
            filled = s_ in slots
            b.append(box(rx + s_ * cw, yy, cw - 3, 26, kind if filled else ""))
            if filled:
                b.append(text(rx + s_ * cw + (cw - 3) / 2, yy + 17, str(slots[s_]), "mo", "middle", fill=colr))
            b.append(text(rx + s_ * cw + (cw - 3) / 2, yy + 40, str(s_), "tk", "middle"))
        order = [slots[s_] for s_ in sorted(slots)]
        b.append(text(rx, yy + 60, (("se lee %s: " % lst(order)) + ("ordenado por casualidad" if k == 0 else "el 8, primero"))
                      if es else (("read as %s: " % lst(order)) + ("sorted by chance" if k == 0 else "8 first")),
                      "tx", fill=colr))
    if es:
        aria = ("A la izquierda, las cuatro pruebas de HumanEval para la función common, que debe devolver, "
                "ordenados y sin repetir, los elementos comunes de dos listas. La solución de ChatGPT las pasa "
                "las cuatro: devuelve [1, 5, 653], [2, 3], [2, 3, 4] y una lista vacía, lo que se esperaba. Debajo, "
                "una entrada que añadió HumanEval+, las listas [6, 8, 1] y [6, 8, 1]: la función devuelve "
                "[8, 1, 6] en lugar de [1, 6, 8]. A la derecha, por qué. CPython guarda un set de enteros pequeños "
                "en una tabla de ocho casillas, cada número en la casilla n mod 8, y lo recorre por orden de "
                "casilla. El set {2, 3, 4} ocupa las casillas 2, 3 y 4 y sale ordenado por casualidad. En {1, 6, 8} "
                "el 8 cae en la casilla 0 y sale el primero.")
    else:
        aria = ("On the left, HumanEval's four tests for the function common, which must return the common "
                "elements of two lists, sorted and without repeats. ChatGPT's solution passes all four: it "
                "returns [1, 5, 653], [2, 3], [2, 3, 4] and an empty list, as expected. Below, an input that "
                "HumanEval+ added, the lists [6, 8, 1] and [6, 8, 1]: the function returns [8, 1, 6] instead of "
                "[1, 6, 8]. On the right, why. CPython stores a set of small integers in an eight-slot table, "
                "each number in slot n mod 8, and reads it in slot order. The set {2, 3, 4} takes slots 2, 3 and 4 "
                "and comes out sorted by chance. In {1, 6, 8} the 8 lands in slot 0 and comes out first.")
    return svg(740, 290, aria, b)


# ─── computed: pass@k, the naive estimator and pass^k ────────────────────────────────────────────

def comb(n, k):
    return math.comb(n, k) if 0 <= k <= n else 0


def pass_at_k_unbiased(n, c, k):
    return 1 - comb(n - c, k) / comb(n, k)


def pass_hat_k_unbiased(n, c, k):
    return comb(c, k) / comb(n, k)


def binom_pmf(n, c, p):
    return comb(n, c) * p ** c * (1 - p) ** (n - c)


def expected_naive(n, p, k):
    return sum(binom_pmf(n, c, p) * (1 - (1 - c / n) ** k) for c in range(n + 1))


N_EX, C_EX, K_EX = 10, 4, 5
P_EST, N_EST = 0.3, 10


def fig_estimador_sesgado(es):
    px, py, W, H = 64, 24, 600, 230
    X = lambda k: px + (k - 1) / (N_EST - 1) * W
    Y = lambda v: py + H - v * H
    b = []
    for k in range(1, N_EST + 1):
        b.append(line(X(k), py, X(k), py + H))
        b.append(text(X(k), py + H + 16, str(k), "tk", "middle"))
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        b.append(line(px, Y(v), px + W, Y(v)))
        b.append(text(px - 8, Y(v) + 4, pct(v * 100, es, 0), "tk", "end"))
    true = [1 - (1 - P_EST) ** k for k in range(1, N_EST + 1)]
    naive = [expected_naive(N_EST, P_EST, k) for k in range(1, N_EST + 1)]
    unb = [sum(binom_pmf(N_EST, c, P_EST) * pass_at_k_unbiased(N_EST, c, k) for c in range(N_EST + 1))
           for k in range(1, N_EST + 1)]
    for t, u in zip(true, unb):
        assert abs(t - u) < 1e-12  # the estimator is unbiased: its mean is the true pass@k
    pts = lambda vs: " ".join("%.1f,%.1f" % (X(k), Y(v)) for k, v in zip(range(1, N_EST + 1), vs))
    b.append('<polyline class="cv" stroke="%s" points="%s"/>' % (ACC, pts(true)))
    b.append('<polyline class="cv d" stroke="%s" points="%s"/>' % (WARN, pts(naive)))
    b.append(text(X(4.4), Y(0.95), "pass@k real" if es else "true pass@k", "tx", "end", fill=ACC))
    b.append(text(X(4.4), Y(0.95) + 15, "(= media del estimador sin sesgo)" if es else "(= the unbiased estimator's mean)",
                  "tx", "end", fill=ACC))
    b.append(text(X(6), Y(naive[5]) + 28,
                  "media del estimador ingenuo, 1 − (1 − c/n)^k" if es else "naive estimator's mean, 1 − (1 − c/n)^k",
                  "tx", fill=WARN))
    b.append(text(px + W / 2, py + H + 34, "k: intentos que se cuentan (de n = 10 generados)" if es
                  else "k: attempts counted (out of n = 10 generated)", "tk", "middle"))
    t5, n5, t10, n10 = true[4], naive[4], true[9], naive[9]
    if es:
        aria = ("Dos curvas que suben con k, de 1 a 10. Un problema que el modelo resuelve el 30 %% de las veces; "
                "se generan 10 soluciones y se cuentan las que pasan. La curva continua es el pass@k real, la "
                "probabilidad de que al menos una de k soluciones pase, y coincide con la media del estimador sin "
                "sesgo. La discontinua es la media del estimador ingenuo, que trata la proporción observada como si "
                "fuera la real: queda siempre por debajo. Con k = 5, %s frente a %s; con k = 10, %s frente a %s. "
                "Con k = 1 coinciden."
                % (pct(t5 * 100, es), pct(n5 * 100, es), pct(t10 * 100, es), pct(n10 * 100, es)))
    else:
        aria = ("Two curves rising with k, from 1 to 10. A problem the model solves 30%% of the time; 10 solutions "
                "are generated and the passing ones counted. The solid curve is the true pass@k, the probability "
                "that at least one of k solutions passes, and it matches the mean of the unbiased estimator. The "
                "dashed one is the mean of the naive estimator, which treats the observed share as if it were the "
                "true one: it always stays below. At k = 5, %s against %s; at k = 10, %s against %s. At k = 1 they "
                "coincide."
                % (pct(t5 * 100, es), pct(n5 * 100, es), pct(t10 * 100, es), pct(n10 * 100, es)))
    return svg(700, py + H + 44, aria, b)


PS = [(0.9, ACC), (0.7, BLUE), (0.3, WARN)]
K_MAX = 20


def fig_pass_k_y_pass_hat_k(es):
    px, py, W, H = 64, 24, 600, 250
    X = lambda k: px + (k - 1) / (K_MAX - 1) * W
    Y = lambda v: py + H - v * H
    b = []
    for k in (1, 5, 10, 15, 20):
        b.append(line(X(k), py, X(k), py + H))
        b.append(text(X(k), py + H + 16, str(k), "tk", "middle"))
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        b.append(line(px, Y(v), px + W, Y(v)))
        b.append(text(px - 8, Y(v) + 4, pct(v * 100, es, 0), "tk", "end"))
    for p, colr in PS:
        at = [1 - (1 - p) ** k for k in range(1, K_MAX + 1)]
        hat = [p ** k for k in range(1, K_MAX + 1)]
        pts = lambda vs: " ".join("%.1f,%.1f" % (X(k), Y(v)) for k, v in zip(range(1, K_MAX + 1), vs))
        b.append('<polyline class="cv" stroke="%s" points="%s"/>' % (colr, pts(at)))
        b.append('<polyline class="cv d" stroke="%s" points="%s"/>' % (colr, pts(hat)))
    lx, ly = px + W - 230, Y(0.70)
    for i, (p, colr) in enumerate(PS):
        b.append(line(lx, ly + i * 16 - 4, lx + 24, ly + i * 16 - 4, stroke=colr, width=2))
        b.append(text(lx + 30, ly + i * 16, ("p = %s en cada intento" if es else "p = %s per attempt")
                      % num(p, es), "tx", fill=colr))
    ly += 3 * 16 + 8
    b.append(line(lx, ly, lx + 24, ly, "ax"))
    b.append(text(lx + 30, ly + 4, "pass@k: acierta alguno de k" if es else "pass@k: at least one of k passes", "tx"))
    b.append('<line class="ax" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" style="stroke-dasharray:5 4"/>'
             % (lx, ly + 18, lx + 24, ly + 18))
    b.append(text(lx + 30, ly + 22, "pass^k: aciertan los k" if es else "pass^k: all k pass", "tx"))
    b.append(text(px + W / 2, py + H + 34, "k: número de intentos" if es else "k: number of attempts", "tk", "middle"))
    if es:
        aria = ("Seis curvas para tres problemas que un modelo resuelve con probabilidad 0,9, 0,7 y 0,3 en cada "
                "intento, con k de 1 a 20. Las continuas son pass@k, la probabilidad de que acierte al menos uno de "
                "k intentos, y suben hacia el 100 %%. Las discontinuas son pass^k, la probabilidad de que acierten "
                "los k, y bajan hacia cero. Las dos parten del mismo punto con k = 1. Con p = 0,7 y cinco intentos, "
                "pass@5 es el %s y pass^5, el %s. Con p = 0,9 y diez intentos, pass^10 es el %s."
                % (pct((1 - 0.3 ** 5) * 100, es), pct(0.7 ** 5 * 100, es), pct(0.9 ** 10 * 100, es)))
    else:
        aria = ("Six curves for three problems a model solves with probability 0.9, 0.7 and 0.3 on each attempt, "
                "with k from 1 to 20. The solid ones are pass@k, the probability that at least one of k attempts "
                "passes, and they rise towards 100%%. The dashed ones are pass^k, the probability that all k pass, "
                "and they fall towards zero. Both start from the same point at k = 1. With p = 0.7 and five "
                "attempts, pass@5 is %s and pass^5, %s. With p = 0.9 and ten attempts, pass^10 is %s."
                % (pct((1 - 0.3 ** 5) * 100, es), pct(0.7 ** 5 * 100, es), pct(0.9 ** 10 * 100, es)))
    return svg(700, py + H + 44, aria, b)


# ─── cited: EvalPlus table 3, greedy pass@1 (%) on HumanEval and HumanEval+ ──────────────────────

EVALPLUS = [
    ("GPT-4", 88.4, 76.2),
    ("WizardCoder-CodeLlama-34B", 73.2, 64.6),
    ("ChatGPT", 73.2, 63.4),
    ("Phind-CodeLlama-34B", 71.3, 67.1),
    ("CodeLlama-34B", 51.8, 42.7),
    ("StarCoder-15B", 34.1, 29.3),
    ("CodeGen-16B", 32.9, 26.8),
]


def fig_humaneval_plus(es):
    px, py, W = 200, 40, 470
    rh = 32
    X = lambda v: px + (v - 20) / (100 - 20) * W
    b = []
    H = rh * len(EVALPLUS)
    for v in (20, 40, 60, 80, 100):
        b.append(line(X(v), py - 8, X(v), py + H))
        b.append(text(X(v), py + H + 16, pct(v, es, 0), "tk", "middle"))
    b.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="none" stroke="%s" stroke-width="1.5"/>' % (px, 18, MUTED))
    b.append(text(px + 10, 22, "HumanEval", "tx", fill=MUTED))
    b.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s"/>' % (px + 100, 18, ACC))
    b.append(text(px + 110, 22, "HumanEval+", "tx", fill=ACC))
    for i, (name, base, plus) in enumerate(EVALPLUS):
        y = py + i * rh + rh / 2
        hl = name in ("ChatGPT", "Phind-CodeLlama-34B", "WizardCoder-CodeLlama-34B")
        b.append(text(px - 12, y + 4, name, "tx", "end", fill=TXT if hl else MUTED))
        b.append(line(X(plus), y, X(base), y, "ax"))
        b.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="none" stroke="%s" stroke-width="1.5"/>' % (X(base), y, MUTED))
        b.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s"/>' % (X(plus), y, ACC if not hl else WARN))
        b.append(text(X(plus) - 9, y + 4, num(plus, es), "tk", "end"))
        b.append(text(X(base) + 9, y + 4, num(base, es), "tk"))
    b.append(text(px + W / 2, py + H + 34, ("pass@1 con decodificación voraz (una respuesta por problema)" if es
                                            else "pass@1 with greedy decoding (one answer per problem)"), "tk", "middle"))
    if es:
        aria = ("Siete modelos y el porcentaje de los 164 problemas que resuelven con una sola respuesta, corregidos "
                "con las pruebas de HumanEval y con las de HumanEval+, que tiene unas 80 veces más, según EvalPlus "
                "(2023). Todos bajan. GPT-4, del 88,4 al 76,2 %. ChatGPT, del 73,2 al 63,4 %. "
                "WizardCoder-CodeLlama-34B, del 73,2 al 64,6 %, y Phind-CodeLlama-34B, del 71,3 al 67,1 %: con las "
                "pruebas originales ninguno de los dos supera a ChatGPT, y con las ampliadas los dos lo superan. "
                "CodeLlama-34B, del 51,8 al 42,7 %; StarCoder-15B, del 34,1 al 29,3 %, y CodeGen-16B, del 32,9 al "
                "26,8 %.")
    else:
        aria = ("Seven models and the share of the 164 problems they solve with a single answer, graded with "
                "HumanEval's tests and with those of HumanEval+, which has about 80 times more, according to "
                "EvalPlus (2023). All of them drop. GPT-4, from 88.4 to 76.2%. ChatGPT, from 73.2 to 63.4%. "
                "WizardCoder-CodeLlama-34B, from 73.2 to 64.6%, and Phind-CodeLlama-34B, from 71.3 to 67.1%: with "
                "the original tests neither beats ChatGPT, and with the extended ones both do. CodeLlama-34B, from "
                "51.8 to 42.7%; StarCoder-15B, from 34.1 to 29.3%, and CodeGen-16B, from 32.9 to 26.8%.")
    return svg(700, py + H + 44, aria, b)


# ─── cited: anatomy of a SWE-bench task (Jimenez et al. 2023, section 2) ────────────────────────

def fig_tarea_swe_bench(es):
    b = []
    # column 1: inputs
    b.append(box(20, 30, 180, 64))
    b.append(text(32, 52, "el repositorio" if es else "the repository", "lb"))
    b.append(text(32, 70, "en el commit anterior al" if es else "at the commit before the", "tx", fill=MUTED))
    b.append(text(32, 85, "arreglo" if es else "fix", "tx", fill=MUTED))
    b.append(box(20, 110, 180, 64))
    b.append(text(32, 132, "la incidencia" if es else "the issue", "lb"))
    b.append(text(32, 150, "el texto que abrió alguien" if es else "the text someone opened", "tx", fill=MUTED))
    b.append(text(32, 165, "en GitHub" if es else "on GitHub", "tx", fill=MUTED))
    # agent
    b.append(arrow(200, 62, 250, 92))
    b.append(arrow(200, 142, 250, 112))
    b.append(box(250, 70, 150, 64, "w"))
    b.append(text(262, 94, "el modelo" if es else "the model", "lb"))
    b.append(text(262, 112, "escribe un parche" if es else "writes a patch", "tx", fill=MUTED))
    b.append(arrow(400, 102, 440, 102))
    # tests
    b.append(box(440, 24, 280, 70, "m"))
    b.append(text(452, 46, "FAIL_TO_PASS", "mo", fill=ACC))
    b.append(text(452, 64, ("fallaban antes del arreglo humano;" if es else "failed before the human fix;"), "tx"))
    b.append(text(452, 80, ("tienen que pasar con el parche" if es else "must pass with the patch"), "tx"))
    b.append(box(440, 110, 280, 70, "m"))
    b.append(text(452, 132, "PASS_TO_PASS", "mo", fill=ACC))
    b.append(text(452, 150, ("ya pasaban (una mediana de 51);" if es else "already passed (a median of 51);"), "tx"))
    b.append(text(452, 166, ("tienen que seguir pasando" if es else "must keep passing"), "tx"))
    b.append(text(580, 202, ("resuelta sólo si pasan todas" if es else "resolved only if all of them pass"), "lb", "middle"))
    # the leak
    b.append(box(20, 226, 380, 54, "x"))
    b.append(text(32, 247, ("lo que nadie miraba: el .git del contenedor" if es
                            else "what nobody was looking at: the container's .git"), "lb", fill=BAD))
    b.append(text(32, 266, ("guardaba commits futuros, el arreglo incluido" if es
                            else "held future commits, the fix included"), "tx"))
    b.append(text(420, 247, "git log --oneline --all", "mo", fill=BAD))
    b.append(text(420, 266, ("y el parche sale del historial" if es else "and the patch comes out of the history"), "tx", fill=MUTED))
    if es:
        aria = ("Esquema de una tarea de SWE-bench. Entran el repositorio, en el commit anterior al arreglo, y la "
                "incidencia que alguien abrió en GitHub. El modelo escribe un parche. Después se ejecutan dos grupos "
                "de pruebas: las FAIL_TO_PASS, que fallaban antes del arreglo humano y tienen que pasar con el "
                "parche, y las PASS_TO_PASS, que ya pasaban, una mediana de 51 por tarea, y tienen que seguir "
                "pasando. La tarea cuenta como resuelta sólo si pasan todas. Debajo, lo que nadie miraba: el "
                "directorio .git del contenedor guardaba commits posteriores, el arreglo incluido, y un git log "
                "--oneline --all bastaba para sacar el parche del historial.")
    else:
        aria = ("Diagram of a SWE-bench task. In go the repository, at the commit before the fix, and the issue "
                "someone opened on GitHub. The model writes a patch. Then two groups of tests run: the FAIL_TO_PASS "
                "ones, which failed before the human fix and must pass with the patch, and the PASS_TO_PASS ones, "
                "which already passed, a median of 51 per task, and must keep passing. The task counts as resolved "
                "only if all of them pass. Below, what nobody was looking at: the container's .git directory held "
                "later commits, the fix included, and a git log --oneline --all was enough to pull the patch out of "
                "the history.")
    return svg(740, 296, aria, b)


FIGS = [
    ("la-funcion-que-no-ordena", fig_la_funcion_que_no_ordena),
    ("estimador-sesgado", fig_estimador_sesgado),
    ("pass-k-y-pass-hat-k", fig_pass_k_y_pass_hat_k),
    ("humaneval-plus", fig_humaneval_plus),
    ("tarea-swe-bench", fig_tarea_swe_bench),
]

if __name__ == "__main__":
    for name, fn in FIGS:
        write(name, "es", fn(True))
        write(name, "en", fn(False))
    # numbers the body quotes
    print("worked example n=%d c=%d k=%d: unbiased pass@k %.4f (C(%d,%d)/C(%d,%d) = %d/%d), naive %.4f"
          % (N_EX, C_EX, K_EX, pass_at_k_unbiased(N_EX, C_EX, K_EX), N_EX - C_EX, K_EX, N_EX, K_EX,
             comb(N_EX - C_EX, K_EX), comb(N_EX, K_EX), 1 - (1 - C_EX / N_EX) ** K_EX))
    print("  (1-c/n)^k = %.4f; pass^k unbiased %.4f" % ((1 - C_EX / N_EX) ** K_EX, pass_hat_k_unbiased(N_EX, C_EX, K_EX)))
    for k in (1, 2, 5, 10):
        print("p=%.1f n=%d k=%2d: true %.4f, E[naive] %.4f" % (P_EST, N_EST, k, 1 - (1 - P_EST) ** k, expected_naive(N_EST, P_EST, k)))
    for p, _ in PS:
        print("p=%.1f: pass@5 %.5f pass^5 %.5f pass@10 %.5f pass^10 %.5f"
              % (p, 1 - (1 - p) ** 5, p ** 5, 1 - (1 - p) ** 10, p ** 10))
    print("tau-bench homogeneous check: 0.612^8 = %.4f" % 0.612 ** 8)
    print("wrote", len(FIGS) * 2, "files to", OUT)
