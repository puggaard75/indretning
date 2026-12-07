"""Bygger værktøjet ud fra src/index.html.

  docs/index.html              Hovedudgaven (anonymiseret stueetage) til GitHub Pages og pc.
  docs/<navn>/index.html       Én side pr. eksempel-etage i examples/<navn>.site.js.
  dist/Indretningsplan-<navn>.html
                               Én fil pr. privat etage i site/<navn>.site.js. site/ og dist/ ignoreres af git.

Findes site/forbudte-ord.txt (ignoreres af git), stopper bygningen, hvis et af ordene står i en offentlig fil.
Alle filer får en Content-Security-Policy, der blokerer al netværkstrafik.
Kør:  python3 scripts/build.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSP = ("<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'unsafe-inline'; "
       "style-src 'unsafe-inline'; img-src data: blob:; font-src data:; connect-src 'none'; media-src 'none'; "
       "object-src 'none'; frame-src 'none'; worker-src 'none'; form-action 'none'; base-uri 'none'\">\n"
       "<meta name=\"referrer\" content=\"no-referrer\">")
MARKER = '<meta charset="utf-8">'
SITE_RE = re.compile(r"/\*<SITE>\*/.*?/\*</SITE>\*/", re.S)


def with_csp(html: str) -> str:
    assert html.count(MARKER) == 1, "Fandt ikke <meta charset> i src/index.html"
    return html.replace(MARKER, MARKER + "\n" + CSP, 1)


def with_site(html: str, site_file: Path) -> str:
    site = site_file.read_text(encoding="utf-8").strip()
    assert len(SITE_RE.findall(site)) == 1, f"{site_file.name} skal indeholde én /*<SITE>*/-blok"
    return SITE_RE.sub(lambda _: site, html)


def write(rel: str, html: str) -> None:
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"Skrev {rel} ({out.stat().st_size // 1024} KB)")


src = (ROOT / "src/index.html").read_text(encoding="utf-8")
assert len(SITE_RE.findall(src)) == 1, "src/index.html skal have præcis én /*<SITE>*/-blok"

public = {"docs/index.html": with_csp(src)}
for ex in sorted((ROOT / "examples").glob("*.site.js")):
    public[f"docs/{ex.name[:-len('.site.js')]}/index.html"] = with_csp(with_site(src, ex))

# Sikkerhed: ingen forbudte ord i de offentlige filer
forbidden_file = ROOT / "site/forbudte-ord.txt"
if forbidden_file.exists():
    words = [w.strip() for w in forbidden_file.read_text(encoding="utf-8").splitlines() if w.strip()]
    tracked = [src] + list(public.values()) + [p.read_text(encoding="utf-8") for p in
               [ROOT / "README.md", *ROOT.glob("examples/*"), *ROOT.glob("scripts/*"), *ROOT.glob("tests/*.py")]]
    for w in words:
        for text in tracked:
            assert w.lower() not in text.lower(), f"Et forbudt ord står i en offentlig fil: {w}"
    print(f"Ingen af de {len(words)} forbudte ord findes i de offentlige filer")

for rel, html in public.items():
    write(rel, html)
for site_file in sorted((ROOT / "site").glob("*.site.js")):
    write(f"dist/Indretningsplan-{site_file.name[:-len('.site.js')]}.html", with_csp(with_site(src, site_file)))
