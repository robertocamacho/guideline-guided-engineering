"""English version of the generated documents: reports 03 and 08 and figures 1-3, written to en/.

The Spanish files are the approved originals. They are read from POC002_OUT (default: this reports folder), after
matrix_md.py, figures.py and guideline_matrix.py, and translated string by string with scripts/english-terms.json.
Values are copied, never recomputed: in a dictionary entry every number is the placeholder "{}", and the numbers of the
Spanish string fill the placeholders of the English one in order (decimal comma -> point). A string without an entry
fails the run, so no Spanish text can reach en/ unnoticed. `english.py --missing` lists those strings.
"""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from paths import *  # noqa: E402,F403
import json, re, sys

# Spanish name -> English name in en/; also used by verify.py for the parity check
NAMES = {"01-informe-ejecutivo.md": "01-executive-report.md", "02-informe-tecnico.md": "02-technical-report.md",
         "03-matriz-consolidada.md": "03-consolidated-matrix.md", "04-hipotesis-y-veredictos.md": "04-hypotheses-and-verdicts.md",
         "05-efectividad-guidelines.md": "05-guideline-effectiveness.md", "06-lecciones-aprendidas.md": "06-lessons-learned.md",
         "07-recomendaciones.md": "07-recommendations.md", "08-matriz-metricas-guidelines.md": "08-guideline-metrics-matrix.md",
         "10-resolucion-hallazgos-revision.md": "10-review-findings-resolution.md",
         "11-clasificacion-promocion-guidelines.md": "11-guideline-classification-promotion.md",
         "12-lineamientos-deterministas.md": "12-deterministic-guidelines.md",
         "13-analisis-externo-sonarcloud-snyk.md": "13-external-analysis-sonarcloud-snyk.md"}
FIGURES = {"fig1-r01-calidad.svg": "fig1-r01-quality.svg", "fig2-r02-humana.svg": "fig2-r02-human.svg",
           "fig3-ganancia-vs-consumo.svg": "fig3-gain-vs-consumption.svg"}
GENERATED = ("03-matriz-consolidada.md", "08-matriz-metricas-guidelines.md")
LINK = re.compile(r"\]\(([^)\s]+)\)")
NUM = re.compile(r"\d+(?:[.,]\d+)*")

def note(es):  # first lines of every English document
    return f"> English translation of [{es}](../{es}). The Spanish edition derives from the approved original and prevails if the two differ."

def slug(heading):
    h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading.strip()).replace("`", "").replace("*", "").lower()
    return re.sub(r"[^\w\- ]", "", h).replace(" ", "-")

def anchors(text):  # GitHub anchors of a document, in order
    out, seen, fence = [], {}, False
    for line in text.splitlines():
        fence ^= line.startswith("```")
        m = None if fence else re.match(r"#+ (.*)", line)
        if m:
            s = slug(m[1]); k = seen.get(s, 0); seen[s] = k + 1
            out.append(f"{s}-{k}" if k else s)
    return out

def target(t, es_dir, en_dir):
    """Link target of the Spanish report `t`, as it must appear in en/. Anchors map by heading order."""
    if re.match(r"[a-z]+:", t):
        return t
    path, _, frag = t.partition("#")
    if path == "en/README.md":
        return "README.md"
    if path in NAMES:
        path_en = NAMES[path]
        if frag:
            es_a, en_a = anchors((es_dir / path).read_text()), anchors((en_dir / path_en).read_text())
            frag = en_a[es_a.index(frag)]
    elif path.startswith("figures/") and path[8:] in FIGURES:
        path_en = "figures/" + FIGURES[path[8:]]
    elif path == "en/":
        path_en = "./"
    else:
        path_en = "../" + path
    return path_en + ("#" + frag if frag else "")

def number(s):
    if re.fullmatch(r"\d+,\d+", s):
        return s.replace(",", ".")
    if re.fullmatch(r"[1-9]\d{0,2}(\.\d{3})+", s):
        return s.replace(".", ",")
    return s

class Translator:
    LABEL = re.compile(r"\*\*([^*]+):\*\* ")
    SAME = re.compile(r"[\W\d_]*|(?:[a-z\d]+_[a-z\d_]+|build)(?:, (?:[a-z\d]+_[a-z\d_]+|build))*|[a-z]+/r\d/v\d|(?:D|DT|ENG|RF|SEC|E|X|T|S|R|V|H)-?\d+"
                      r"|RUN/[\w./:-]+(?:; s\d\d/[\w./:-]+)*|[A-Z\d]{4}|s\d\d|(?:R\d\d, )*R\d\d|(?:[VRS]\d+(?:/| · )?)+|(?:[a-e]\d+,?)+|n/r|(?:(?:n/d|\d+)/?)+")
    def __init__(self, terms, decimals):
        self.terms, self.decimals, self.missing = terms, decimals, []
    def text(self, s):
        """One string: a dictionary entry, or a known structure whose parts are translated one by one."""
        if not s or self.SAME.fullmatch(s):
            return self.numbers(s)
        key = NUM.sub("{}", s)
        if key in self.terms:
            vals = iter(NUM.findall(s)); out = self.terms[key] or key
            return re.sub(r"\{\}", lambda m: self.num(next(vals)), out)
        if self.LABEL.match(s):  # "**Label:** value. **Label:** value."
            parts = self.LABEL.split(s)[1:]
            return "".join(f"**{self.text(k)}:** " + self.value(v) for k, v in zip(parts[::2], parts[1::2]))
        for sep in (" | ", "; revisión de señales V3: "):
            if sep in s:
                a, b = s.split(sep, 1)
                return self.text(a) + (sep if sep == " | " else "; V3 signal review: ") + self.text(b)
        m = re.match(r"((?:[XE]\d\d|[A-Z]+-\d+ —) )(.+)", s)
        if m:
            return m[1] + self.text(m[2])
        self.missing.append(key)
        return s
    def value(self, v):
        body, end = re.fullmatch(r"(.*?)(\.? ?)", v, re.S).groups()
        return self.text(body) + end
    def num(self, s):
        return number(s) if self.decimals else s
    def numbers(self, s):
        return NUM.sub(lambda m: self.num(m[0]), s)
    def line(self, l):
        ind, mark, body = re.match(r"(\s*)((?:#+|-) )?(.*)", l).groups()
        if body.startswith("|"):
            cells = re.split(r"(?<!\\)\|", body)
            if all(re.fullmatch(r"\s*:?-*:?\s*", c) for c in cells):
                return l
            return ind + "|".join(re.match(r"\s*", c)[0] + self.text(c.strip()) + (re.search(r"\s*$", c)[0] if c.strip() else "") for c in cells)
        return ind + (mark or "") + self.text(body)
    def svg(self, s):
        head, rest = s.split("</style>", 1)
        sub = lambda t: re.sub(r'(?<=aria-label=")[^"]+|(?<=>)[^<>]+(?=<)', lambda m: self.text(m[0]) if m[0].strip() else m[0], t)
        return re.sub(r'(?<=aria-label=")[^"]+', lambda m: self.text(m[0]), head) + "</style>" + sub(rest)

def main():
    terms = json.loads((Path(__file__).resolve().parent / "english-terms.json").read_text())
    en = OUT / "en"; (en / "figures").mkdir(parents=True, exist_ok=True)
    missing = []
    for f in GENERATED:
        tr = Translator(terms, decimals=f.startswith("08"))  # report 03 already uses the decimal point
        lines = (OUT / f).read_text().split("\n")
        links = [LINK.findall(l) for l in lines]
        out = [tr.line(LINK.sub("](@)", l)) for l in lines]
        for i, tg in enumerate(links):
            it = iter(tg)
            out[i] = re.sub(r"\]\(@\)", lambda m: f"]({target(next(it), REP, REP / 'en')})", out[i])
        (en / NAMES[f]).write_text("\n".join([out[0], "", note(f)] + out[1:]))
        missing += tr.missing
    for es, name in FIGURES.items():
        tr = Translator(terms, decimals=False)
        (en / "figures" / name).write_text(tr.svg((OUT_FIG / es).read_text()))
        missing += tr.missing
    missing = list(dict.fromkeys(missing))
    if "--missing" in sys.argv:
        print(json.dumps(missing, ensure_ascii=False, indent=0))
    elif missing:
        sys.exit(f"{len(missing)} strings without an English entry in english-terms.json: {missing[:5]}")

if __name__ == "__main__":
    main()
