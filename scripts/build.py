#!/usr/bin/env python3
"""The 100 most borrowed books each year at Seattle Public Library (standard library only).

python3 scripts/build.py            ask the city's data service for each year's totals, keep them in archive/, build data/
python3 scripts/build.py --offline  rebuild from archive/
Paper, e-book and audiobook loans of the same book are added together: same title (without subtitle) and author's surname.
"""
import csv, datetime, gzip, io, json, re, sys, time, unicodedata, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; RAW = ROOT / "archive" / "checkouts.json.gz"
API = "https://data.seattle.gov/resource/tmmm-ytt6.json"; KINDS = ("BOOK", "EBOOK", "AUDIOBOOK"); KEEP, TOP = 2500, 100
FIRST = 2005; NOW = datetime.date.today().year

def ask(q):
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode({"$query": q}), headers={"User-Agent": "DataHub (+https://datahub.io)"})
    for i in range(5):
        try: return json.load(urllib.request.urlopen(req, timeout=170))
        except (OSError, ValueError):
            if i == 4: raise
            time.sleep(10 * (i + 1))
def titles(y): return y, ask(f"select title,creator,materialtype,sum(checkouts) as n where checkoutyear='{y}' and materialtype in ('BOOK','EBOOK','AUDIOBOOK') group by title,creator,materialtype order by n desc limit {KEEP}")

if "--offline" not in sys.argv:
    with ThreadPoolExecutor(4) as pool:
        totals = pool.submit(ask, "select checkoutyear,materialtype,sum(checkouts) as n,max(checkoutmonth::number) as last where materialtype in ('BOOK','EBOOK','AUDIOBOOK') group by checkoutyear,materialtype limit 1000")
        got = {y: rows for y, rows in pool.map(titles, range(FIRST, NOW + 1)) if rows}
    RAW.write_bytes(gzip.compress(json.dumps({"retrieved": datetime.date.today().isoformat(), "totals": totals.result(), "titles": got}, ensure_ascii=False, separators=(",", ":")).encode(), 9, mtime=0))
raw = json.loads(gzip.decompress(RAW.read_bytes()))

plain = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFKD", s.replace("&", "and")).encode("ascii", "ignore").decode().lower()).strip()
def book(r):
    """(key, title, author) for one catalogue line. Paper: 'James : a novel / Percival Everett.' + 'Everett, Percival'. Digital: 'James: A Novel (unabridged)' + 'Percival Everett'."""
    t, c = r["title"], (r.get("creator") or "").strip()
    paper = r["materialtype"] == "BOOK"
    head, _, tail = t.partition(" / ")
    head = re.sub(r"\[[^\]]*\]|\((?:un)?abridged\)|\([^)]*(?:book club|prize|award|finalist|winner|edition|selection|bestsell|pick)[^)]*\)", "", head, flags=re.I)
    short, *sub = [x.strip(" .:") for x in re.split(r"\s*[:=;]\s|:$|\s:\s*", head, maxsplit=1)]; sub = sub[0] if sub else ""
    if paper and c:
        parts = [p.strip() for p in c.split(",")]; last = parts[0]; author = (re.sub(r"\(.*?\)", "", parts[1]).strip() + " " + last) if len(parts) > 1 and not parts[1][:1].isdigit() else last
    else:
        who = c or re.sub(r"^(by|written by|words by|story by)\s+", "", re.split(r"[;,]| and | with ", tail)[0].strip(" ."), flags=re.I); author = who.split(",")[0].strip(); last = author.split()[-1] if author else ""
    return (re.sub(r"^(the|a|an) ", "", plain(short)), plain(last).split(" ")[-1] if plain(last) else ""), short, sub, author.strip()

NOT_BOOKS = re.compile(r"uncatalogu?ed|<unknown title>|board books? \d{4}|.*\[(videorecording|sound recording)", re.I)
# a short title carrying three or more different subtitles is a series ("Junie B., first grader : ..."), so its books stay apart
ONE_BOOK = {"dune", "atomic habits", "hidden life of trees", "your money or your life", "dinner in an instant", "fifty shades of grey", "fifty shades darker", "fifty shades freed"}  # one book under many subtitles
SERIES = {"wheres waldo", "wings of fire", "star wars"}  # many books, one short title
subs = {}
for rows in raw["titles"].values():
    for r in rows:
        k, t, sub, a = book(r); x = plain(sub)
        if x and not re.search(r"novel|memoir|stories|edition|thriller|mystery|^(a|an|the|how|why|and|my|one) ", x): subs.setdefault(k, set()).add(x)
# old catalogue lines have a bare title and no author: take the author from another line with the same title, if only one author has it
known = {}
for rows in raw["titles"].values():
    for r in rows:
        k, t, sub, a = book(r)
        if a:
            for x in {plain(t), plain(t + " " + sub)}: known.setdefault(re.sub(r"^(the|a|an) ", "", x), {}).setdefault(k[1], (k, t, sub, a))
def lookup(r):
    k, t, sub, a = book(r); hit = {} if a else known.get(k[0], {})
    return next(iter(hit.values())) if len(hit) == 1 else (k, t[:1].upper() + t[1:], sub, a)
series = {k for k, v in subs.items() if len(v) > 2 and k[0] not in ONE_BOOK}

out, years = [], []
tot = {(int(r["checkoutyear"]), r["materialtype"]): (int(r["n"]), int(r["last"])) for r in raw["totals"]}
for y, rows in sorted((int(k), v) for k, v in raw["titles"].items()):
    n = {k: tot.get((y, k), (0, 0))[0] for k in KINDS}; assert sum(n.values()) > 0, y
    years.append({"year": y, "months": f"{'4' if y == 2005 else '1'}-{max(tot[y, k][1] for k in KINDS if (y, k) in tot)}", "paper": n["BOOK"], "ebook": n["EBOOK"], "audiobook": n["AUDIOBOOK"], "total": sum(n.values())})
    b = {}
    for r in rows:
        if NOT_BOOKS.match(r["title"]): continue
        k, t, sub, a = lookup(r)
        if (k in series or k[0] in SERIES) and sub: k, t = (k[0] + " " + plain(sub), k[1]), f"{t}{'' if t[-1:] in '?!' else ':'} {sub}"
        e = b.setdefault(k, {"t": {}, "a": {}, **dict.fromkeys(KINDS, 0)}); m = int(r["n"]); e[r["materialtype"]] += m
        w = m * (1 if r["materialtype"] == "BOOK" else 1000); e["t"][t] = e["t"].get(t, 0) + w; e["a"][a] = e["a"].get(a, 0) + (w if a else 0)
    best = lambda d: max(d, key=d.get)
    top = sorted(b.values(), key=lambda e: (-sum(e[k] for k in KINDS), best(e["t"])))[:TOP]; assert len(top) == TOP, y
    for i, e in enumerate(top, 1): out.append({"year": y, "rank": i, "title": best(e["t"]), "author": best(e["a"]), "loans": sum(e[k] for k in KINDS), "paper": e["BOOK"], "ebook": e["EBOOK"], "audiobook": e["AUDIOBOOK"]})
assert [r["year"] for r in years] == list(range(FIRST, years[-1]["year"] + 1)), "a year is missing"
if "-v" in sys.argv: print(len(series), sorted(series)[:400])
def write(name, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as h: o = csv.DictWriter(h, list(rows[0]), lineterminator="\n"); o.writeheader(); o.writerows(rows)
    print(name, len(rows), "rows to", rows[-1]["year"])
write("top-100.csv", out); write("loans-by-year.csv", years)
