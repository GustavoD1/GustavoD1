"""Dibuja los SVG animados del README (claro y oscuro).

    uv run --with fonttools python assets/build.py

El texto se convierte en trazos con fuentes de macOS, porque GitHub no deja cargar
fuentes dentro de una imagen. Para cambiar una frase, un lenguaje o un color, edita y vuelve a lanzarlo.
"""
import math
import re
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection, TTFont

OUT = Path(__file__).parent
# Los bucles arrancan ya avanzados (retardo negativo) para que el primer fotograma esté completo.
SYS = Path("/System/Library/Fonts")
THEMES = {
    "light": dict(ink="#1f2328", dim="#8c959f", soft="#59636e", steel="#6e7781", steel2="#afb8c1",
                  verbo="#ff7a8a", jade="#17795a", paper="#eef1f4", line="#c4ccd4",
                  say=("#b35c00", "#d4365a", "#17795a"), rust="#c4552d", alvei="#17201c"),
    "dark": dict(ink="#f0f6fc", dim="#59636e", soft="#9198a1", steel="#8b949e", steel2="#59636e",
                 verbo="#ff7a8a", jade="#4fd1a5", paper="#1c222b", line="#3d444d",
                 say=("#ffd166", "#ff7a8a", "#4fd1a5"), rust="#e8794a", alvei="#e6e9e3"),
}
RED, YELLOW = "#c8102e", "#ffb81c"  # colores oficiales de los discos de 25 y 15 kg


def font(path, sub=None):
    if path.suffix != ".ttc":
        return TTFont(path)
    for f in TTCollection(path).fonts:
        if f["name"].getDebugName(2) == sub or f["name"].getDebugName(17) == sub:
            return f
    raise SystemExit(f"No encuentro {sub} en {path}")


SERIF = font(SYS / "Supplemental/Charter.ttc", "Roman")
SANS = font(SYS / "Avenir Next.ttc", "Medium")
SANS_B = font(SYS / "Avenir Next.ttc", "Demi Bold")
BOLD = font(SYS / "Avenir Next.ttc", "Bold")
HEAVY = font(SYS / "Avenir Next.ttc", "Heavy")


def text(f, s, size, x=0.0, y=0.0):
    """Devuelve (trazo, ancho) del texto con la línea base en (x, y)."""
    k, gs, cmap = size / f["head"].unitsPerEm, f.getGlyphSet(), f.getBestCmap()
    pen, x0 = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")), x
    for ch in s:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += gs[g].width * k
    return pen.getCommands(), x - x0


def frames(name, stops):
    """stops: [(porcentaje, 'css')]"""
    return f"@keyframes {name}{{" + "".join(f"{p:.2f}%{{{css}}}" for p, css in stops) + "}"


def svg(name, theme, w, h, title, css, body):
    (OUT / f"{name}-{theme}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{escape(title)}</title><style>{css}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        f"</style>{body}</svg>\n")


# ---------------------------------------------------------------- cabecera: press banca
LETTERS = {  # caja de 84 x 200, trazo de 32
    "G": "M68 72V42A26 26 0 0 0 16 42V158A26 26 0 0 0 68 158V110H40",
    "U": "M16 0V158A26 26 0 0 0 68 158V0",
    "S": "M68 64V42A26 26 0 0 0 16 42V56C16 104 68 96 68 144V158A26 26 0 0 1 16 158V136",
    "T": "M0 16H84M42 16V200",
    "A": "M16 200V42A26 26 0 0 1 68 42V200M16 130H68",
    "V": None,
    "O": "M68 42A26 26 0 0 0 16 42V158A26 26 0 0 0 68 158Z",
}
# (%, bajada de la barra, inclinación en grados, curva hasta el siguiente punto)
REP = [(0, 0, 0, "linear"), (36, 0, 0, "ease-in-out"), (39, -4, 0, "cubic-bezier(.5,0,.4,1)"),
       (51, 90, 0, "linear"), (54, 90, 0, "cubic-bezier(.2,.7,.4,1)"), (60, 54, .3, "ease-in-out"),
       (63, 50, 1.7, "ease-in-out"), (66, 53, -1.9, "ease-in-out"), (69, 46, 1.9, "ease-in-out"),
       (72, 48, -1.5, "ease-in-out"), (75, 40, 1.3, "ease-in"), (80, 16, -.6, "ease-out"),
       (84, -6, 0, "ease-in-out"), (87, 0, 0, "linear"), (100, 0, 0, "linear")]


def hero(theme, c):
    bar_y, top, high, left = 150, 156, 200, 180
    css = [".r{animation:9s infinite}", ".bar{animation-name:bar;transform-origin:500px 150px}",
           frames("bar", [(p, f"transform:translateY({d}px) rotate({a}deg);animation-timing-function:{e}")
                          for p, d, a, e in REP])]
    body = []
    for i, ch in enumerate("GUSTAVO"):
        x = left + i * 92.7
        mid = x + 42
        stops = []
        for p, d, a, e in REP:
            drop = d + math.tan(math.radians(a)) * (mid - 500)
            stops.append((p, f"transform:scale({1 + .1 * drop / high:.4f},{1 - drop / high:.4f});"
                             f"animation-timing-function:{e}"))
        css += [f".l{i}{{animation-name:l{i};transform-origin:{mid:.1f}px {top + high}px}}", frames(f"l{i}", stops)]
        shape = (f'<path d="{LETTERS[ch]}" fill="none" stroke="{c["ink"]}" stroke-width="32"/>' if LETTERS[ch]
                 else f'<path d="M0 0H33L42 128L51 0H84L61 200H23Z" fill="{c["ink"]}"/>')
        body.append(f'<g class="r l{i}"><g transform="translate({x:.1f} {top})">{shape}</g></g>')

    def plate(x, w, color):
        return (f'<rect x="{x}" y="{bar_y - 115}" width="{w}" height="230" rx="9" fill="{color}"/>'
                f'<path d="M{x + 5} {bar_y - 104}V{bar_y + 104}M{x + w - 5} {bar_y - 104}V{bar_y + 104}" '
                f'stroke="#000" stroke-opacity=".22" stroke-width="2"/>')

    bar = [f'<rect x="6" y="{bar_y - 9}" width="160" height="18" rx="4" fill="{c["steel"]}"/>',
           f'<rect x="834" y="{bar_y - 9}" width="160" height="18" rx="4" fill="{c["steel"]}"/>',
           f'<rect x="160" y="{bar_y - 6}" width="680" height="12" fill="{c["steel"]}"/>',
           f'<rect x="162" y="{bar_y - 17}" width="9" height="34" rx="3" fill="{c["steel2"]}"/>',
           f'<rect x="829" y="{bar_y - 17}" width="9" height="34" rx="3" fill="{c["steel2"]}"/>',
           plate(98, 62, RED), plate(48, 47, YELLOW),
           plate(840, 62, RED), plate(905, 47, YELLOW),
           f'<rect x="29" y="{bar_y - 20}" width="16" height="40" rx="4" fill="{c["steel2"]}"/>',
           f'<rect x="955" y="{bar_y - 20}" width="16" height="40" rx="4" fill="{c["steel2"]}"/>']
    body.append(f'<g class="r bar">{"".join(bar)}</g>')
    svg("hero", theme, 1000, 384, "Gustavo bench-pressing a loaded barbell", "".join(css), "".join(body))


# ---------------------------------------------------------------- Verbo: lee y sigue la palabra
def verbo(theme, c):
    size, x0, T = 49, 176, 9.0
    lines = [("En un lugar de la Mancha,", 92), ("de cuyo nombre no quiero acordarme", 164)]
    space = text(SERIF, " ", size)[1]
    words = []
    for line, y in lines:
        x = x0
        for w in line.split():
            d, tw = text(SERIF, w, size, x, y)
            words.append((d, x, y, tw, len(w)))
            x += tw + space
    # cada palabra dura según su longitud; pausa en la coma
    t, start, total = 6.0, [], sum(n + 2 for *_, n in words) + 4
    for i, (*_, n) in enumerate(words):
        dur = (n + 2) / total * 66
        start.append((t, t + dur))
        t += dur + (4 / total * 66 if i == 5 else 0)
    css, marks, inks = [f".w,.m,.b{{animation:{T}s {-.76 * T:.2f}s infinite linear}}.m{{opacity:0}}"], [], []
    for i, ((a, b), (d, x, y, tw, n)) in enumerate(zip(start, words)):
        css.append(f".w{i}{{animation-name:w{i}}}.m{i}{{animation-name:m{i}}}")
        css.append(frames(f"w{i}", [(0, f"fill:{c['dim']}"), (a, f"fill:{c['dim']}"), (a + .3, "fill:#1f2328"),
                                    (b, "fill:#1f2328"), (b + .3, f"fill:{c['ink']}"), (95, f"fill:{c['ink']}"),
                                    (99, f"fill:{c['dim']}"), (100, f"fill:{c['dim']}")]))
        css.append(frames(f"m{i}", [(0, "opacity:0"), (a, "opacity:0"), (a + .3, "opacity:1"), (b, "opacity:1"),
                                    (b + .3, "opacity:0"), (100, "opacity:0")]))
        marks.append(f'<rect class="m m{i}" x="{x - 6:.1f}" y="{y - 42}" width="{tw + 12:.1f}" height="58" rx="5" fill="{c["verbo"]}"/>')
        inks.append(f'<path class="w w{i}" d="{d}" fill="{c["ink"]}"/>')
    bars, heights = [], [26, 50, 66, 42, 22]
    for i, h in enumerate(heights):
        stops, on = [(0, "transform:scaleY(.18)"), (5, "transform:scaleY(.18)")], start[0][0]
        k = 0
        while on < start[-1][1]:
            level = .35 + .65 * abs(math.sin(k * 1.9 + i * 1.3))
            stops.append((on, f"transform:scaleY({level:.2f})"))
            on, k = on + 2.4, k + 1
        stops += [(start[-1][1] + 1, "transform:scaleY(.18)"), (100, "transform:scaleY(.18)")]
        css.append(f".b{i}{{animation-name:b{i};transform-origin:0 110px}}" + frames(f"b{i}", stops))
        bars.append(f'<rect class="b b{i}" x="{48 + i * 14}" y="{110 - h / 2}" width="8" height="{h}" rx="4" fill="#1f2328"/>')
    svg("verbo", theme, 1000, 220, "Verbo reads Don Quixote aloud and highlights each word", "".join(css),
        f'<circle cx="80" cy="110" r="64" fill="{c["verbo"]}"/>' + "".join(bars + marks + inks))


# ---------------------------------------------------------------- Kibo: el ninja que contesta con tus notas
def kibo(theme, c):
    T = 11
    q, qw = text(SANS, "Where did I leave the report?", 40, 212, 66)
    a, aw = text(SANS_B, "Section 3. The chart needs redoing.", 40, 212, 126)
    n, nw = text(SANS, "From your notes, without leaving your Mac.", 31, 212, 180)
    css = (f".k{{animation:{T}s {-.7 * T:.2f}s infinite}}"
           ".q{animation-name:q;animation-timing-function:steps(29)}.a{animation-name:a}.n{animation-name:n}"
           ".eyes{animation-name:look}.lid{animation-name:blink;transform-origin:0 122px}"
           ".tail{animation:tail 1.1s infinite alternate ease-in-out;transform-origin:158px 86px}"
           ".t2{animation-duration:1.4s;animation-delay:-.6s}"
           + frames("q", [(0, "transform:scaleX(0)"), (4, "transform:scaleX(0)"), (18, "transform:scaleX(1)"), (100, "transform:scaleX(1)")])
           + frames("a", [(0, "opacity:0"), (32, "opacity:0"), (35, "opacity:1"), (100, "opacity:1")])
           + frames("n", [(0, "opacity:0"), (43, "opacity:0"), (46, "opacity:1"), (100, "opacity:1")])
           + frames("look", [(0, "transform:translate(0,0)"), (4, "transform:translate(0,0)"), (7, "transform:translate(11px,-5px)"),
                             (18, "transform:translate(11px,-5px)"), (21, "transform:translate(-9px,5px)"), (25, "transform:translate(-9px,5px)"),
                             (28, "transform:translate(9px,5px)"), (32, "transform:translate(0,0)"), (100, "transform:translate(0,0)")])
           + frames("blink", [(0, "transform:scaleY(1)"), (32, "transform:scaleY(1)"), (33, "transform:scaleY(.1)"), (34, "transform:scaleY(1)"),
                              (62, "transform:scaleY(1)"), (63, "transform:scaleY(.1)"), (64, "transform:scaleY(1)"), (100, "transform:scaleY(1)")])
           + frames("tail", [(0, "transform:rotate(-7deg)"), (100, "transform:rotate(9deg)")]))
    face = ('<path class="tail" d="M154 78C168 70 178 74 192 62L194 80C180 88 170 88 154 92Z" fill="#c8373c"/>'
            '<path class="tail t2" d="M154 82C168 86 174 98 188 98L182 114C168 112 162 100 154 94Z" fill="#e5484d"/>'
            '<clipPath id="t"><rect x="8" y="36" width="150" height="150" rx="34"/></clipPath><g clip-path="url(#t)">'
            '<rect x="8" y="36" width="150" height="150" fill="#3b4252"/><rect x="8" y="76" width="150" height="24" fill="#e5484d"/>'
            '<g class="k eyes"><g class="k lid"><rect x="47" y="116" width="25" height="12" rx="6" fill="#f4f6f2"/>'
            '<rect x="94" y="116" width="25" height="12" rx="6" fill="#f4f6f2"/></g></g></g>')
    svg("kibo", theme, 1000, 220, "Kibo answers from your notes without leaving the Mac", css,
        face + f'<clipPath id="c"><rect class="k q" x="212" y="20" width="{qw + 4:.1f}" height="62" style="transform-origin:212px 0"/></clipPath>'
        f'<path clip-path="url(#c)" d="{q}" fill="{c["soft"]}"/><path class="k a" d="{a}" fill="{c["ink"]}"/>'
        f'<path class="k n" d="{n}" fill="{c["jade"]}"/>')


# ---------------------------------------------------------------- tiktok-viewer: vídeo -> nota
def tiktok(theme, c):
    T, cyan, pink = 10, "#25c9d0", "#fe2c55"
    css = [f".v{{animation:{T}s {-.84 * T:.2f}s infinite linear}}"]
    cuts = [(4, 24), (24, 44), (44, 64)]
    # los tres planos del vídeo, en una caja de 100 x 178
    shots = [f'<rect width="100" height="178" fill="{pink}"/><circle cx="50" cy="78" r="24" fill="#fff"/><path d="M12 178C12 128 88 128 88 178Z" fill="#fff"/>',
             '<rect width="100" height="178" fill="#3b4252"/>' + "".join(
                 f'<rect x="{x}" y="{y}" width="{w}" height="9" rx="4.5" fill="{f}"/>' for x, y, w, f in
                 [(14, 44, 40, pink), (26, 64, 56, "#fff"), (26, 84, 38, cyan), (26, 104, 50, "#fff"), (14, 124, 28, pink)]),
             f'<rect width="100" height="178" fill="{cyan}"/><path transform="translate(12.5 21) scale(.75)" d="M50 48L61 74L89 76L67 94L74 121L50 106L26 121L33 94L11 76L39 74Z" fill="#1c222b"/>']
    body = [f'<rect x="12" y="8" width="116" height="204" rx="20" fill="{c["ink"]}"/><clipPath id="s"><rect x="20" y="16" width="100" height="188" rx="13"/></clipPath><g clip-path="url(#s)">']
    for i, (a, b) in enumerate(cuts):
        body.append(f'<g class="v s{i}"{"" if i == 2 else " opacity=%s0%s" % (chr(34), chr(34))}><g transform="translate(20 16) scale(1 1.06)">{shots[i]}</g></g>')
        show = [(0, f"opacity:{int(i == 0)}")]
        if i:
            show += [(a, "opacity:0"), (a + .01, "opacity:1")]
        show += [(b, "opacity:1"), (b + .01, "opacity:0"), (100, "opacity:0")] if i < 2 else [(97, "opacity:1"), (97.01, "opacity:0"), (100, "opacity:0")]
        if i == 0:
            show[-1:] = [(97, "opacity:0"), (97.01, "opacity:1"), (100, "opacity:1")]
        css.append(f".s{i}{{animation-name:s{i}}}" + frames(f"s{i}", show))
    body.append("</g>")

    def appear(cls, at):
        css.append(f".{cls}{{animation-name:{cls}}}" + frames(cls, [(0, "opacity:0"), (at, "opacity:0"), (at + 1, "opacity:1"),
                                                                    (95, "opacity:1"), (98, "opacity:0"), (100, "opacity:0")]))
    for label, y in (("Said", 56), ("Shown", 122), ("Written", 188)):
        body.append(f'<path d="{text(SANS_B, label, 33, 176, y)[0]}" fill="{c["ink"]}"/>')
    for i in range(27):  # lo que se dice
        h = 10 + 34 * abs(math.sin(i * 1.7) * math.cos(i * .45))
        appear(f"a{i}", 4 + i * 60 / 27)
        body.append(f'<rect class="v a{i}" x="{330 + i * 13}" y="{45 - h / 2:.1f}" width="7" height="{h:.1f}" rx="3.5" fill="{pink}"/>')
    for i, (a, _) in enumerate(cuts):  # lo que se ve
        appear(f"f{i}", a + 1)
        body.append(f'<g class="v f{i}"><clipPath id="f{i}"><rect x="{330 + i * 92}" y="86" width="80" height="50" rx="6"/></clipPath>'
                    f'<g clip-path="url(#f{i})"><g transform="translate({330 + i * 92} 44) scale(.8)">{shots[i]}</g></g></g>')
    x = 330  # lo que se lee
    for i, w in enumerate(["git", "clone", "this", "repo"]):
        d, tw = text(SANS, w, 33, x, 188)
        appear(f"o{i}", 26 + i * 5)
        body.append(f'<path class="v o{i}" d="{d}" fill="{c["soft"]}"/>')
        x += tw + 10
    # la nota
    body.append(f'<path d="M784 12H934L976 54V196A12 12 0 0 1 964 208H784A12 12 0 0 1 772 196V24A12 12 0 0 1 784 12Z" fill="{c["paper"]}" stroke="{c["line"]}" stroke-width="2"/>'
                f'<path d="M934 12V42A12 12 0 0 0 946 54H976" fill="none" stroke="{c["line"]}" stroke-width="2"/>')
    for i, (y, w, h, f) in enumerate([(46, 96, 13, c["ink"]), (82, 152, 8, c["soft"]), (102, 134, 8, c["soft"]), (122, 146, 8, c["soft"]), (156, 88, 8, cyan), (176, 112, 8, cyan)]):
        css.append(f".n{i}{{animation-name:n{i};transform-origin:798px 0}}" + frames(f"n{i}", [
            (0, "transform:scaleX(0)"), (66 + i * 2.6, "transform:scaleX(0)"), (68.6 + i * 2.6, "transform:scaleX(1)"),
            (96, "transform:scaleX(1)"), (98, "transform:scaleX(0)"), (100, "transform:scaleX(0)")]))
        body.append(f'<rect class="v n{i}" x="798" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="{f}"/>')
    svg("tiktok-viewer", theme, 1000, 220, "A TikTok becomes a note with what is said, shown and written on screen", "".join(css), "".join(body))


# ---------------------------------------------------------------- presentación: la frase y el tablero avanzan juntos
def intro(theme, c):
    size, x, T, step = 74, 8, 13, 88
    says = ["idea to backlog.", "backlog to sprint.", "sprint to release."]
    css, body, slot = [f".p,.c{{animation:{T}s infinite cubic-bezier(.6,0,.2,1)}}.still{{display:none}}"
                       "@media (prefers-reduced-motion:reduce){.p{display:none}.still{display:inline}}"], [], 100 / 3
    for i, line in enumerate(["I’m a software engineer", "who takes products from"]):
        body.append(f'<path d="{text(HEAVY, line, size, x, 74 + i * step)[0]}" fill="{c["ink"]}"/>')
    base = 74 + 2 * step
    body.append(f'<path class="still" d="{text(HEAVY, "idea to release.", size, x, base)[0]}" fill="{c["say"][2]}"/>'
                f'<clipPath id="r"><rect x="0" y="{base - 66}" width="1000" height="{step}"/></clipPath><g clip-path="url(#r)">')
    for i, say in enumerate(says):
        a, b = i * slot, (i + 1) * slot
        inn, out, off = "transform:translateY(0)", f"transform:translateY(-{step}px)", f"transform:translateY({step}px)"
        stops = ([(0, inn), (b - 4, inn), (b, out + ";animation-timing-function:step-end"), (b + .01, off), (96, off), (100, inn)] if i == 0 else
                 [(0, off), (a - 4, off), (a, inn), (b - 4, inn), (b, out), (100, out)])
        css.append(f".p{i}{{animation-name:p{i}}}" + frames(f"p{i}", stops))
        body.append(f'<g class="p p{i}"{"" if i == 0 else f" transform={chr(34)}translate(0 {step}){chr(34)}"}>'
                    f'<path d="{text(HEAVY, say, size, x, base)[0]}" fill="{c["say"][i]}"/></g>')
    body.append("</g>")

    # tablero: una idea se parte en cinco tareas, cada una con su responsable, y vuelven a juntarse como producto
    cols, w, top, h, gap = [8, 260, 512, 764], 228, 372, 34, 8
    for i, (cx, name) in enumerate(zip(cols, ["Idea", "Backlog", "Sprint", "Release"])):
        body.append(f'<path d="{text(SANS_B, name, 32, cx, 346)[0]}" fill="{c["soft"]}"/>'
                    f'<rect x="{cx}" y="{top - 12}" width="{w}" height="226" rx="10" fill="{c["paper"]}"/>')
    people = ["#c8102e", "#ffb81c", "#ff7a8a", "#25c9d0", "#17a673"]
    tight, tall = lambda i: top + 18 + i * h, lambda i: top + i * (h + gap)  # junto (idea, producto) y suelto (tareas)
    order = [2, 0, 4, 1, 3]  # no todas las tareas acaban a la vez
    pad, still = 12, [(3, 0), (3, 1), (2, 0), (2, 1), (1, 0)]  # still: columna y puesto sin animación
    body.append('<g class="c all">')
    for i, who in enumerate(people):
        at = lambda col, y: f"transform:translate({cols[col] + pad}px,{y}px)"
        k = order.index(i)
        t1, t2, t3 = 7 + i * 2.2, 38 + k * 2.4, 68 + k * 2.2
        css.append(f".c{i}{{animation-name:c{i}}}" + frames(f"c{i}", [
            (0, at(0, tight(i))), (t1, at(0, tight(i))), (t1 + 6, at(1, tall(i))), (t2, at(1, tall(i))), (t2 + 6, at(2, tall(i))),
            (t3, at(2, tall(i))), (t3 + 6, at(3, tight(i))), (100, at(3, tight(i)))]))
        css.append(f".w{i}{{animation-name:w{i}}}" + frames(f"w{i}", [
            (0, "opacity:0"), (t2 + 5, "opacity:0"), (t2 + 8, "opacity:1"), (t3 + 5, "opacity:1"), (t3 + 7, "opacity:0"), (100, "opacity:0")]))
        body.append(f'<g class="c c{i}" transform="translate({cols[still[i][0]] + pad} {tall(still[i][1])})"><rect width="{w - 2 * pad}" height="{h}" rx="6" fill="#ffd166"/>'
                    f'<rect x="12" y="13" width="{[96, 128, 74, 112, 88][i]}" height="8" rx="4" fill="#1f2328" fill-opacity=".55"/>'
                    f'<circle class="c w{i}" cx="{w - 2 * pad - 19}" cy="{h / 2}" r="11" fill="{who}" stroke="#fff" stroke-width="2"/></g>')
    bw, bh = w - 2 * pad, 5 * h
    box = f'width="{bw}" height="{bh}" rx="6"'
    css += [".idea{animation-name:idea}.done{animation-name:done}.tick{stroke-dasharray:1 3;animation-name:tick}.all{animation-name:all}",
            frames("idea", [(0, "opacity:1"), (5, "opacity:1"), (7, "opacity:0"), (96.5, "opacity:0"), (99.5, "opacity:1"), (100, "opacity:1")]),
            frames("done", [(0, "opacity:0"), (83.5, "opacity:0"), (86, "opacity:1"), (100, "opacity:1")]),
            frames("tick", [(0, "stroke-dashoffset:1.2"), (85.5, "stroke-dashoffset:1.2"), (89, "stroke-dashoffset:0"), (100, "stroke-dashoffset:0")]),
            frames("all", [(0, "opacity:1"), (96.5, "opacity:1"), (99.5, "opacity:0"), (100, "opacity:0")])]
    y0 = tight(0)
    body.append(f'<g class="c done" opacity="0"><rect x="{cols[3] + pad}" y="{y0}" {box} fill="#17a673" stroke="#17a673" stroke-width="3"/>'
                f'<path class="c tick" pathLength="1" transform="translate({cols[3] + pad + bw / 2} {y0 + bh / 2})" d="M-32 2L-9 25L34 -24" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/></g></g>'
                f'<g class="c idea" opacity="0"><rect x="{cols[0] + pad}" y="{y0}" {box} fill="#ffd166"/>'
                f'<g transform="translate({cols[0] + pad + bw / 2} {y0 + bh / 2})" fill="none" stroke="#1f2328" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">'
                '<path d="M-15 27C-15 14 -30 8 -30 -13A30 30 0 0 1 30 -13C30 8 15 14 15 27ZM-12 42H12"/></g></g>')
    svg("intro", theme, 1000, 596, "I’m a software engineer who takes products from idea to release", "".join(css), "".join(body))


# ---------------------------------------------------------------- título de la sección de productos
def products(theme, c):
    svg("products", theme, 1000, 96, "Products I’ve built", "", f'<path d="{text(HEAVY, "Products I’ve built", 60, 8, 66)[0]}" fill="{c["ink"]}"/>')


# ---------------------------------------------------------------- lenguajes: macizos los que uso, a medio dibujar los que aprendo
def languages(theme, c):
    body = [f'<path d="{text(SANS, "I work with", 32, 10, 46)[0]}" fill="{c["soft"]}"/>',
            f'<path d="{text(SANS, "I’m learning", 32, 10, 176)[0]}" fill="{c["soft"]}"/>']
    x = 8
    for lang in ["Python", "TypeScript", "JavaScript", "Java"]:
        d, w = text(BOLD, lang, 50, x, 102)
        body.append(f'<path d="{d}" fill="{c["ink"]}"/>')
        x += w + 38
    css = [".d{fill:none;stroke-width:3.5;stroke-dasharray:1 2;animation:draw 9s infinite ease-in-out}",
           frames("draw", [(0, "stroke-dashoffset:1"), (26, "stroke-dashoffset:0"), (88, "stroke-dashoffset:0"), (100, "stroke-dashoffset:-1")])]
    body.append('<linearGradient id="sw" gradientUnits="userSpaceOnUse" x1="400" y1="190" x2="800" y2="310"><stop stop-color="#f9a032"/><stop offset="1" stop-color="#f05138"/></linearGradient>')
    x, n = 6, 0
    for lang, stroke in (("Rust", c["rust"]), ("Swift", "url(#sw)")):
        for ch in lang:
            d, w = text(HEAVY, ch, 150, x, 306)
            for contour in re.findall(r"M[^M]+", d):
                body.append(f'<path class="d" pathLength="1" d="{contour}" stroke="{stroke}" style="animation-delay:{n * .12 - 5.4:.2f}s"/>')
            x, n = x + w + 7, n + 1
        x += 48
    svg("languages", theme, 1000, 326, "I work with Python, TypeScript, JavaScript and Java. I am learning Rust and Swift", "".join(css), "".join(body))


# ---------------------------------------------------------------- Alvei: el logo se dibuja solo
def alvei(theme, c):
    parts = ["M8 50A22 22 0 1 0 52 50A22 22 0 1 0 8 50", "M52 28V72", "M72 6V72", "M88 28C91 68 99 90 108 90S125 68 128 28",
             "M144 50H188A22 22 0 1 0 181.6 65.6", "M206 28V72"]
    css = [".d{stroke-dasharray:1 3;animation:draw 10s infinite ease-in-out}.dot{animation:dot 10s -5.2s infinite}",
           frames("draw", [(0, "stroke-dashoffset:1.2"), (8, "stroke-dashoffset:0"), (92, "stroke-dashoffset:0"), (99, "stroke-dashoffset:-1.2"), (100, "stroke-dashoffset:-1.2")]),
           frames("dot", [(0, "opacity:0"), (4, "opacity:0"), (6, "opacity:1"), (92, "opacity:1"), (95, "opacity:0"), (100, "opacity:0")])]
    logo = "".join(f'<path class="d" pathLength="1" d="{d}" style="animation-delay:{i * .32 - 7:.2f}s"/>' for i, d in enumerate(parts))
    svg("alvei", theme, 1000, 190, "Alvei, a small independent app studio", "".join(css),
        f'<g transform="translate(6 34) scale(1.3)" fill="none" stroke="{c["alvei"]}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round">{logo}'
        f'<circle class="dot" cx="206" cy="9" r="6" fill="{c["alvei"]}" stroke="none"/></g>'
        f'<path d="{text(BOLD, "Missing an app?", 50, 370, 88)[0]}" fill="{c["ink"]}"/>'
        f'<path d="{text(SANS, "Send your idea to Alvei.", 40, 370, 144)[0]}" fill="{c["soft"]}"/>')


for theme, colors in THEMES.items():
    for draw in (hero, intro, products, verbo, kibo, tiktok, languages, alvei):
        draw(theme, colors)
print(*sorted(f"{p.name} {p.stat().st_size // 1024} KB" for p in OUT.glob("*.svg")), sep="\n")
