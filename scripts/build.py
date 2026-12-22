"""Build data/*.csv from archive/ (NASA Five Millennium Catalog of Solar Eclipses).
    python3 scripts/build.py        (standard library only)

eclipses.csv: every eclipse. total-eclipses.csv: the total ones, for the chart.
next-total-eclipses.csv: total eclipses 2027 to 2050 with the places NASA names in the path.
eclipses-by-century.csv: counts by type.
Every row of NASA's CSV is checked against the same row on NASA's 50 century pages, every date against
its Julian Day number, and the counts by type against NASA's statistics table. Any mismatch stops the build.
"""
import csv, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "archive"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
LONG = "January February March April May June July August September October November December".split()
TYPE = {"P": "Partial", "A": "Annular", "T": "Total", "H": "Hybrid"}
SAROS = {"b": "First", "m": "Middle", "e": "Last"}


def stop(msg):
    raise SystemExit("build: " + msg)


def day_number(y, m, d):
    """Julian Day number at noon. Julian calendar up to 4 October 1582, Gregorian from 15 October 1582."""
    greg = (y, m, d) >= (1582, 10, 15)
    a = (14 - m) // 12
    yy, mm = y + 4800 - a, m + 12 * a - 3
    n = d + (153 * mm + 2) // 5 + 365 * yy + yy // 4
    return n - yy // 100 + yy // 400 - 32045 if greg else n - 32083


def calendar(n):
    """The date for a Julian Day number, same calendar rule."""
    if n >= 2299161:
        a = n + 32044
        b = (4 * a + 3) // 146097
        c = a - 146097 * b // 4
    else:
        b, c = 0, n + 32082
    d = (4 * c + 3) // 1461
    e = c - 1461 * d // 4
    m = (5 * e + 2) // 153
    return 100 * b + d - 4800 + m // 10, m + 3 - 12 * (m // 10), e - (153 * m + 2) // 5 + 1


def iso(y, m, d):
    return f"{'-' if y < 0 else ''}{abs(y):04d}-{m:02d}-{d:02d}"


def era(y):
    return f"AD {y}" if y > 0 else f"{1 - y} BC"


def trim(x, places):
    s = f"{float(x):.{places}f}".rstrip("0").rstrip(".") if places else f"{float(x):.0f}"
    return "0" if s in ("-0", "") else s


def near(a, b, tol):
    return abs(float(a) - float(b)) <= tol + 1e-9


# NASA's century pages, for checking
stats, pages = [], {}
for line in (ARCHIVE / "century-pages.txt").read_text(encoding="utf-8").splitlines():
    if line.startswith("##"):
        continue
    if "\t" in line:
        c = line.split("\t")
        a = re.fullmatch(r"(-?\d{4}) to (-?\d{4})", c[0])
        stats.append((int(a[1]), int(a[2]), int(c[1]), int(c[2]), *(tuple(map(int, re.findall(r"\d+", x))) for x in c[3:5]), int(c[5])))
        continue
    f = line.split()
    pages[int(f[0])] = f
if len(stats) != 50 or len(pages) != 11898:
    stop(f"{len(stats)} centuries, {len(pages)} rows on the century pages")

with open(ARCHIVE / "eclipse_besselian_from_mysqldump2.csv", newline="", encoding="utf-8") as f:
    src = list(csv.DictReader(f))
need = {"year", "month", "day", "td_ge", "dt", "saros", "eclipse_type", "gamma", "magnitude", "lat_ge", "lng_ge",
        "lat_dd_ge", "lng_dd_ge", "sun_alt", "sun_azm", "path_width", "central_duration", "duration_secs", "cat_no",
        "julian_date"}
if need - set(src[0]):
    stop(f"columns gone from the source: {need - set(src[0])}")
if [float(r["cat_no"]) for r in src] != list(range(1, 11899)):
    stop("catalogue numbers are not 1 to 11898 in order")

rows = []
for r in src:
    n = int(float(r["cat_no"]))
    y, m, d = int(r["year"]), int(r["month"]), int(r["day"])
    code = r["eclipse_type"].strip()
    kind, extra = code[0], code[1:]
    if kind not in TYPE or extra not in ("", "b", "e", "m", "n", "s", "+", "-", "2", "3"):
        stop(f"{n}: type {code}")
    hh, mm, ss = map(int, r["td_ge"].split(":"))
    secs = hh * 3600 + mm * 60 + ss
    if not near(day_number(y, m, d) - 0.5 + secs / 86400, r["julian_date"], 0.001):
        stop(f"{n}: date {y}-{m}-{d} does not match Julian Day {r['julian_date']}")
    central = kind != "P" and extra not in ("+", "-")
    one_edge = extra in ("n", "s")
    dur, width = float(r["duration_secs"]), float(r["path_width"])
    # NASA writes 0 where there is no centre line (no duration) or no two-edged path (no width)
    if (dur > 0) != central or (width > 0) != (central and not one_edge):
        stop(f"{n}: {code} has duration {dur} and width {width}")
    lat, lon = float(r["lat_dd_ge"]), float(r["lng_dd_ge"])

    # the same eclipse on the century page
    p = pages[n]
    pos = [f"{abs(float(v)):.0f}" for v in (lat, lon)]
    same = [int(p[1]) == y, MONTHS.index(p[2]) + 1 == m, int(p[3]) == d, p[4] == r["td_ge"], near(p[5], r["dt"], 0.51),
            int(p[6]) == int(r["luna_num"]), int(p[7]) == int(r["saros"]), p[8] == code, near(p[10], r["gamma"], 0.00006), near(p[11], r["magnitude"], 0.00006),
            near(p[12][:-1], abs(lat), 0.56), near(p[13][:-1], abs(lon), 0.56), near(p[14], r["sun_alt"], 0.56),
            (p[12][-1] == "S") == (lat < 0) or abs(lat) < 0.6, (p[13][-1] == "W") == (lon < 0) or abs(lon) < 0.6 or abs(lon) > 179.4]
    if central:
        same += [p[15] == "-" if one_edge else near(p[15], width, 0.56), p[16] == r["central_duration"]]
        q = re.fullmatch(r"(\d\d)m(\d\d)s", r["central_duration"])
        same.append(near(int(q[1]) * 60 + int(q[2]), dur, 0.56))
    if not all(same):
        stop(f"{n}: CSV and century page differ: {same} {p}")

    ut = day_number(y, m, d) * 86400 + secs - round(float(r["dt"]))
    uy, um, ud = calendar(ut // 86400)
    t = ut % 86400
    rows.append({
        "catalog_number": n, "date": iso(y, m, d), "year": y, "month": m, "day": d, "year_name": era(y),
        "time_td": r["td_ge"], "delta_t_seconds": trim(r["dt"], 1), "date_ut": iso(uy, um, ud),
        "time_ut": f"{t // 3600:02d}:{t // 60 % 60:02d}:{t % 60:02d}", "type": TYPE[kind], "type_code": code,
        "path": "" if kind == "P" else "No centre line" if not central else "One edge" if one_edge else "Full",
        "magnitude": trim(r["magnitude"], 5), "gamma": trim(r["gamma"], 5), "latitude": trim(lat, 2),
        "longitude": trim(lon, 2), "sun_altitude": trim(r["sun_alt"], 1), "sun_azimuth": trim(r["sun_azm"], 1),
        "path_width_km": trim(width, 1) if width else "", "duration_seconds": trim(dur, 1) if dur else "",
        "saros_number": int(r["saros"]), "saros_position": SAROS.get(extra, "")})

by_century = []
for lo, hi, total, partial, annular, tot, hybrid in stats:
    c = [r for r in rows if lo <= r["year"] <= hi]
    k = {t: [sum(r["type"] == t and (r["path"] == "No centre line") == nc for r in c) for nc in (False, True)] for t in TYPE.values()}
    if (len(c), sum(k["Partial"]), tuple(k["Annular"]), tuple(k["Total"]), sum(k["Hybrid"])) != (total, partial, annular, tot, hybrid):
        stop(f"{lo} to {hi}: counts {k} differ from NASA's statistics")
    by_century.append({"first_year": lo, "last_year": hi, "century": f"{era(lo)} to {era(hi)}", "total": sum(k["Total"]),
                       "annular": sum(k["Annular"]), "hybrid": sum(k["Hybrid"]), "partial": partial, "all_eclipses": total})
if {t: sum(r["type"] == t for r in rows) for t in TYPE.values()} != {"Partial": 4200, "Annular": 3956, "Total": 3173, "Hybrid": 569}:
    stop("totals by type differ from NASA's")

# Places named in NASA's decade tables, with its abbreviations and spellings written out
WORDS = [(r"\bN\. ?Z\.", "New Zealand"), (r"\bS\. Africa", "South Africa"), (r"\bN\. Dakota", "North Dakota"),
         (r"\bRep\.", "Republic"), (r"\bFr\. Guyana", "French Guiana"), (r"\bIndondesia", "Indonesia"),
         (r"\bSwaziland", "Eswatini"), (r"\bne (?=[A-Z])", "north-eastern "), (r"\bn Pacific", "North Pacific"),
         (r"\bs Pacific", "South Pacific"), (r"\bn (?=[A-Z])", "northern "), (r"\bs US", "southern USA"),
         (r"\bs (?=[A-Z])", "southern "), (r"\be (?=[A-Z])", "eastern ")]
# Two or three of those places for the chart
SHORT = {"2027-08-02": "Spain, Egypt, Saudi Arabia", "2028-07-22": "Australia, New Zealand", "2030-11-25": "South Africa, Australia",
         "2033-03-30": "Alaska, Russia", "2034-03-20": "Nigeria, Egypt, India", "2035-09-02": "China, Korea, Japan",
         "2037-07-13": "Australia, New Zealand", "2038-12-26": "Australia, New Zealand", "2039-12-15": "Antarctica",
         "2041-04-30": "Angola, Uganda, Kenya", "2042-04-20": "Malaysia, Philippines", "2043-04-09": "Russia",
         "2044-08-23": "Greenland, Canada, Montana", "2045-08-12": "USA, Haiti, Brazil", "2046-08-02": "Brazil, Angola, South Africa",
         "2048-12-05": "Chile, Argentina, Botswana"}
places = {}
for line in (ARCHIVE / "decade-tables.txt").read_text(encoding="utf-8").splitlines():
    c = line.split("\t")
    y, m, d = c[0].split()
    where = re.search(r"\[(?:Total|Hybrid): ?(.*)\]", c[6])[1]
    for a, b in WORDS:
        where = re.sub(a, b, where)
    places[iso(int(y), MONTHS.index(m) + 1, int(d))] = where
coming = []
for r in rows:
    if r["type"] == "Total" and 2027 <= r["year"] <= 2050:
        where = places[r["date"]]
        missing = [w for w in SHORT[r["date"]].split(", ") if w not in where]
        if missing or r["date"] != r["date_ut"]:
            stop(f"{r['date']}: {missing} not in {where}, or the UT date differs")
        coming.append({**r, "where_total": where, "label": f"{r['day']} {MONTHS[r['month'] - 1]} {r['year']}: {SHORT[r['date']]}"})


def write(name, cols, data):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    print(f"{name}: {len(data)} rows")


(ROOT / "data").mkdir(exist_ok=True)
write("eclipses.csv", list(rows[0]), rows)
write("total-eclipses.csv", ["catalog_number", "date", "year", "year_name", "duration_seconds", "latitude", "longitude", "path_width_km", "saros_number"],
      [r for r in rows if r["type"] == "Total"])
write("next-total-eclipses.csv", ["date", "time_ut", "label", "duration_seconds", "where_total", "latitude", "longitude", "path_width_km", "saros_number"], coming)
write("eclipses-by-century.csv", list(by_century[0]), by_century)
