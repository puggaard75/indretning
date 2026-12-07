"""Bygger værktøjet ud fra src/index.html.

  docs/index.html          Den offentlige demo (fiktiv etage) til GitHub Pages.
  dist/<navn>.html         Én fil pr. privat etage i site/<navn>.site.js. Både site/ og dist/ ignoreres af git.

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


def write(rel: str, html: str) -> None:
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"Skrev {rel} ({out.stat().st_size // 1024} KB)")


src = (ROOT / "src/index.html").read_text(encoding="utf-8")
assert len(SITE_RE.findall(src)) == 1, "src/index.html skal have præcis én /*<SITE>*/-blok"

# Offentlig demo
write("docs/index.html", with_csp(src))

# Private etager: site/*.site.js -> dist/*.html
for site_file in sorted((ROOT / "site").glob("*.site.js")):
    site = site_file.read_text(encoding="utf-8").strip()
    assert len(SITE_RE.findall(site)) == 1, f"{site_file.name} skal indeholde én /*<SITE>*/-blok"
    # Sikkerhed: intet fra en privat etage må ligge i de offentlige filer
    public = src + (ROOT / "docs/index.html").read_text(encoding="utf-8")
    for line in (l.strip() for l in site.splitlines()):
        if len(line) > 25 and not line.startswith(("//", "/*", "}", "]", "draw(", "furniture:", "areas:", "teams:")):
            assert line not in public, f"Offentlig fil indeholder en linje fra {site_file.name}: {line[:60]}"
    name = site_file.name[: -len(".site.js")]
    write(f"dist/Indretningsplan-{name}.html", with_csp(SITE_RE.sub(lambda _: site, src)))
