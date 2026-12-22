"""Download NASA's Five Millennium Catalog of Solar Eclipses into archive/.
    python3 scripts/fetch.py        (standard library only, about two minutes)

Writes eclipse_besselian_from_mysqldump2.csv as downloaded (every eclipse, one row each), and
century-pages.txt: the statistics page and the 50 century tables as plain text, used by build.py to
check the CSV. decade-tables.txt: NASA's own list of the countries in the path of each total and hybrid
eclipse from 2021 to 2050, from three more pages. sources.json holds the URL, bytes, sha256 and date of each download, pages included.
The catalogue is finished, so this only needs running again if NASA corrects it.
"""
import datetime, hashlib, html, json, pathlib, re, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
SITE = "https://eclipse.gsfc.nasa.gov/"
CSV = "eclipse_besselian_from_mysqldump2.csv"


def label(y):  # -1999 -> "-1999", 0 -> "0000", 1 -> "0001"
    return f"{'-' if y < 0 else ''}{abs(y):04d}"


def get(path):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(SITE + path, headers={"User-Agent": UA}), timeout=60) as r:
                body = r.read()
            break
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {SITE + path}: {e}")
            time.sleep(5 * attempt)
    print(f"{path}: {len(body)} bytes", flush=True)
    files.append({"url": SITE + path, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    time.sleep(1)
    return body


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))


files = []
ARCHIVE.mkdir(exist_ok=True)
(ARCHIVE / CSV).write_bytes(get(CSV))
files[-1]["name"] = CSV

home = get("SEcat5/SEcatalog.html").decode("utf-8", "replace")
table = home[home.index("Number of Hybrid Eclipses"):]
out = ["## statistics"]
for tr in re.findall(r"<tr.*?</tr>", table, re.S):
    cells = [" ".join(text(c).split()) for c in re.findall(r"<td.*?</td>", tr, re.S)]
    if len(cells) == 6:
        out.append("\t".join(cells))
if len(out) != 51:
    raise SystemExit(f"fetch: {len(out) - 1} centuries in the statistics table, expected 50")
for start in range(-1999, 3000, 100):
    name = f"SEcat5/SE{label(start)}-{label(start + 99)}.html"
    page = get(name).decode("utf-8", "replace")
    out.append(f"## {name}")
    for block in re.findall(r"<pre>(.*?)</pre>", page, re.S):
        out += [line.rstrip() for line in text(block).splitlines() if re.match(r"\s*\d{5}\s", line)]
(ARCHIVE / "century-pages.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"century-pages.txt: {len(out)} lines")

out = []
for decade in (2021, 2031, 2041):
    page = get(f"SEdecade/SEdecade{decade}.html").decode("utf-8", "replace")
    for tr in re.findall(r"<tr.*?</tr>", page, re.S):
        cells = [" ".join(text(c).split()) for c in re.findall(r"<td.*?</td>", tr, re.S)]
        if len(cells) == 7 and cells[2] in ("Total", "Hybrid"):
            out.append("\t".join(cells))
(ARCHIVE / "decade-tables.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"decade-tables.txt: {len(out)} lines")
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
