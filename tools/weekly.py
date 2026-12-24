#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 nokychub
"""Write the weekly report from the public data of nokychub.com.

Usage: weekly.py [--from 2026-12-21 --to 2026-12-27] [--proxy socks5h://127.0.0.1:9050] [--out DIR]
Without dates it reports from the last report up to the last Sunday, and does nothing when that report is there.
Needs curl. Every sentence is computed from the numbers; nothing is written by hand.
"""
import argparse, collections, csv, datetime, html, io, json, os, re, subprocess, sys

SITE = "https://nokychub.com"
TAGS = "#Monero #Zcash #NoKYC #nokychub #NotEvenYourAge"
XMR, ZEC = "#ff8a00", "#f4b728"  # the coins' colours on the site
COLS = ["date", "services", "monero", "zcash", "both", "only_monero", "only_zcash", "neither", "monero_a", "monero_b", "monero_c", "zcash_a", "zcash_b",
        "zcash_c", "zcash_shielded", "zcash_transparent", "monero_onion", "zcash_onion", "delisted", "scam_reports", "cautions", "fake_copies"]


def fetch(path, proxy, optional=False):
    cmd = ["curl", "-sS", "-m", "60", "--retry", "2", "--max-filesize", "20000000", "-w", "\n%{http_code}"] + (["--proxy", proxy] if proxy else [])
    body, code = subprocess.run(cmd + [SITE + path], check=True, stdout=subprocess.PIPE).stdout.decode("utf-8").rsplit("\n", 1)
    if code == "404" and optional:
        return ""
    if code != "200":
        sys.exit(f"{path}: answer {code}, nothing was written")
    return body


def day(d):
    return f"{d.day} {d:%B %Y}"


def md(s):  # text from the site inside our Markdown
    return re.sub(r"([\\`*_\[\]<>|])", r"\\\1", " ".join(html.unescape(s).split()))


def n_of(n, one, many=None):
    return f"{n or 'no'} {one if n == 1 else many or one + 's'}"


def changelog(first, last, proxy):
    """The entries of the public changelog between two days, oldest first."""
    out, page = [], 1
    line = re.compile(r"^- (\d{1,2} \w{3} \d{4}) (Grade change|New listing|[A-Z][a-z ]+?) \[(.+)\]\(<([^>]+)>\)")
    while page < 60:
        text = fetch(f"/changelog.md?page={page}", proxy)
        rows = [m.groups() for m in map(line.match, text.splitlines()) if m]
        for d, kind, what, url in rows:
            at = datetime.datetime.strptime(d, "%d %b %Y").date()
            if first <= at <= last:
                out.append((at, kind, html.unescape(what), url))
        m = re.search(r"Page (\d+) of (\d+)", text)
        if not m or int(m[1]) >= int(m[2]) or rows and datetime.datetime.strptime(rows[-1][0], "%d %b %Y").date() < first:
            return out[::-1]
        page += 1
    sys.exit("the changelog has too many pages")


def zcash_only(first, last, proxy):
    """The changelog has no services of the Zcash section; its feed has them (the newest 50 events)."""
    out, items = [], re.findall(r"<item>(.*?)</item>", fetch("/zcash/feed.xml", proxy), re.S)
    for it in items:
        kind, _, what = html.unescape(re.search(r"<title>(.*?)</title>", it, re.S)[1]).partition(": ")
        at = datetime.datetime.strptime(re.search(r"<pubDate>(.*?)</pubDate>", it)[1], "%a, %d %b %Y %H:%M:%S %z").date()
        if first <= at <= last:
            out.append((at, kind, what, html.unescape(re.search(r"<link>(.*?)</link>", it)[1])))
    if len(items) >= 50 and at >= first:
        sys.exit("the Zcash feed does not reach back to the first day: take a shorter period")
    return out[::-1]


def grade_moves(log):
    """The net change of each grade: first grades, and moves from one grade to another."""
    seen = collections.OrderedDict()
    for _, kind, what, url in log:
        m = re.match(r"(.+) (\S+) → (\S+)(?: \(.*\))?$", what) if kind == "Grade change" else None
        if m:
            seen.setdefault(url, [m[1], m[2], m[3]])[2] = m[3]
    first, moved = [], []
    for url, (name, a, b) in seen.items():
        if a in "ABC" and b in "ABC" and a != b:
            moved.append((name, a, b, url))
        elif a not in "ABC" and b in "ABC":
            first.append((name, b, url))
    return first, moved


def fold(n, lines):
    """A long list goes behind a click."""
    return lines if n <= 40 else [f"<details><summary>Show all {n}</summary>", ""] + lines + ["", "</details>"]


def esc(s):
    return html.escape(str(s), quote=True)


def chart(cats, when):
    """Monero to the left, Zcash to the right, one row per category."""
    rows = sorted((c for c in cats if c["monero"] or c["zcash"]), key=lambda c: (-c["monero"] - c["zcash"], c["name"]))
    top = max(max(c["monero"], c["zcash"]) for c in rows)
    W, H0, RH, MID, HALF, MAXW = 1000, 118, 40, 500, 95, 330
    H = H0 + RH * len(rows) + 58
    t = lambda x, y, s, size=17, fill="#c9c9c9", a="start", w=500: f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{a}" font-weight="{w}">{esc(s)}</text>'
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Listed services that take Monero and Zcash, by category" font-family="Archivo, \'Segoe UI\', Helvetica, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" rx="10" fill="#0b0b0b"/>', f'<rect y="{H-8}" width="{W}" height="8" fill="{XMR}"/>',
         t(MID, 44, "Who takes what", 26, "#fff", "middle", 700),
         f'<rect x="{MID-HALF-MAXW}" y="70" width="14" height="14" rx="3" fill="{XMR}"/>', t(MID-HALF-MAXW+22, 83, "Monero", 18, "#fff", w=700),
         f'<rect x="{MID+HALF+MAXW-14}" y="70" width="14" height="14" rx="3" fill="{ZEC}"/>', t(MID+HALF+MAXW-22, 83, "Zcash", 18, "#fff", "end", 700),
         t(MID, 83, "services per category", 15, "#8f8f8f", "middle")]
    for i, c in enumerate(rows):
        y = H0 + i * RH
        o.append(t(MID, y + 21, c["name"], 17, "#fff", "middle", 600))
        for v, color, side in ((c["monero"], XMR, -1), (c["zcash"], ZEC, 1)):
            w = round(MAXW * v / top)
            x0 = MID + side * HALF
            if w:
                r = min(4, w)
                e = x0 + side * w
                o.append(f'<path d="M{x0} {y+4}H{e-side*r}Q{e} {y+4} {e} {y+4+r}V{y+26-r}Q{e} {y+26} {e-side*r} {y+26}H{x0}Z" fill="{color}"/>')
            o.append(t(x0 + side * (w + 9), y + 21, v, 16, "#c9c9c9" if v else "#8f8f8f", "end" if side < 0 else "start", 600))
    o += [t(MID, H - 26, f"nokychub.com, {when}, CC BY 4.0", 14, "#8f8f8f", "middle"), "</svg>"]
    return "\n".join(o) + "\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--from", dest="a", type=datetime.date.fromisoformat)
    p.add_argument("--to", dest="b", type=datetime.date.fromisoformat)
    p.add_argument("--proxy", default="")
    p.add_argument("--out", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "weekly"))
    q = p.parse_args()
    hist_path = os.path.join(q.out, "history.csv")
    try:
        with open(hist_path, encoding="utf-8", newline="") as f:
            hist = list(csv.DictReader(f))
    except OSError:
        hist = []
    if not q.a or not q.b:
        today = datetime.datetime.now(datetime.timezone.utc).date()
        q.b = today - datetime.timedelta(days=today.isoweekday())
        q.a = datetime.date.fromisoformat(hist[-1]["date"]) + datetime.timedelta(days=1) if hist else q.b - datetime.timedelta(days=6)
    if q.a > q.b:
        print("nothing to report yet")
        return
    hist = [h for h in hist if h["date"] < q.b.isoformat()]
    stats = json.loads(fetch("/api/v1/stats.json", q.proxy))
    coins, m, z = stats["coins"], stats["coins"]["monero"], stats["coins"]["zcash"]
    cautions = json.loads(fetch("/api/v1/cautions.json", q.proxy))["cautions"]
    fakes = fetch("/api/v1/fake-copies.json", q.proxy, optional=True)
    fakes = json.loads(fakes)["fake_copies"] if fakes else None
    log = changelog(q.a, q.b, q.proxy)
    known = {(k, u) for _, k, _, u in log}
    log += [e for e in zcash_only(q.a, q.b, q.proxy) if (e[1], e[3]) not in known]
    now = dict(zip(COLS, [q.b.isoformat(), coins["services"], m["services"], z["services"], coins["both"], coins["only_monero"], coins["only_zcash"], coins["neither"],
               *(m["grades"][g] for g in "ABC"), *(z["grades"][g] for g in "ABC"), z["shielded"], z["transparent_only"], m["with_onion"], z["with_onion"],
               stats["totals"]["delisted"], stats["totals"]["scam_reports"], len(cautions), "" if fakes is None else len(fakes)]))
    if coins["services"] < 50 or coins["both"] + coins["only_monero"] + coins["only_zcash"] + coins["neither"] != coins["services"]:
        sys.exit("stats.json looks wrong, nothing was written")

    old = hist[-1] if hist else None

    def delta(k):
        if not old or old.get(k) in ("", None) or now[k] == "":
            return ""
        d = int(now[k]) - int(old[k])
        return "no change" if d == 0 else f"{d:+d}"

    new = [(what, url) for _, kind, what, url in log if kind == "New listing"]
    first, moved = grade_moves(log)
    other = [(kind, what, url) for _, kind, what, url in log if kind not in ("New listing", "Grade change")]
    pct = lambda a, b: round(100 * a / b) if b else 0
    graded = lambda c: sum(c["grades"][g] for g in "ABC")
    L = [f"# {day(q.a)} to {day(q.b)}", "", f'<img src="charts/{q.b}.svg" alt="Listed services that take Monero and Zcash, by category" width="100%">', "", "## In short", ""]
    # what happened
    s = [f"This period: {n_of(len(new), 'new listing')}, {n_of(len(first), 'first grade')}, {n_of(len(moved), 'changed grade')}" + ("." if other else ", no delisting and no new scam report.")]
    if other:
        cnt = collections.Counter(k for k, _, _ in other)
        s.append("Also: " + ", ".join(n_of(v, k.lower()) for k, v in cnt.most_common()) + ".")
    if moved:
        worse = sum(a < b for _, a, b, _ in moved)
        s.append(f"Of the changed grades, {worse} went down and {len(moved)-worse} went up.")
    L += ["- " + " ".join(s)]
    dm, dz = delta("monero"), delta("zcash")
    s = f"Monero works at {m['services']} of {coins['services']} listed services, Zcash at {z['services']}. {coins['both']} take both."
    if old and dm and dz:
        s += f" Since {day(datetime.date.fromisoformat(old['date']))}: Monero {dm}, Zcash {dz}."
    L += ["- " + s]
    gm, gz = graded(m), graded(z)
    if gm and gz:
        L += [f"- Grade A (never asks): {pct(m['grades']['A'], gm)}% of the graded services that take Monero, {pct(z['grades']['A'], gz)}% of those that take Zcash."]
    lead = [c for c in coins["categories"] if c["zcash"] > c["monero"]]
    if lead:
        L += ["- Zcash is ahead of Monero in " + ", ".join(f"{c['name']} ({c['zcash']} to {c['monero']})" for c in lead) + ". Everywhere else Monero leads or they are level."]
    else:
        L += ["- Zcash is ahead of Monero in no category."]
    L += [f"- Of the {z['services']} services that take Zcash, {z['shielded']} say they take shielded payments, {z['transparent_only']} take transparent ones only, {z['not_stated']} do not say."]
    # numbers
    title = {"services": "Listed services", "monero": "Take Monero", "zcash": "Take Zcash", "both": "Take both", "only_monero": "Only Monero", "only_zcash": "Only Zcash",
             "monero_onion": "Take Monero and have an onion address", "zcash_onion": "Take Zcash and have an onion address", "zcash_shielded": "Take shielded Zcash",
             "delisted": "Delisted services on record", "scam_reports": "Scam reports", "cautions": "Caution cases", "fake_copies": "Fake copies on the public list"}
    head = f"Since {day(datetime.date.fromisoformat(old['date']))}" if old else ""
    L += ["", "## The numbers", "", f"| | Now |{' ' + head + ' |' if old else ''}", "|---|--:|" + ("--:|" if old else "")]
    L += [f"| {v} | {now[k]} |" + (f" {delta(k)} |" if old else "") for k, v in title.items() if now[k] != ""]
    L += ["", "## Monero and Zcash by category", "", "The number of listed services in brackets.", "", "| Category | Monero | Zcash |", "|---|--:|--:|"]
    L += [f"| {md(c['name'])} ({c['services']}) | {c['monero']} · {pct(c['monero'], c['services'])}% | {c['zcash']} · {pct(c['zcash'], c['services'])}% |" for c in coins["categories"]]
    L += ["", "| Grade | Take Monero | Take Zcash |", "|---|--:|--:|"]
    L += [f"| {g} | {m['grades'][k]} | {z['grades'][k]} |" for g, k in (("A, never asks", "A"), ("B, only when flagged", "B"), ("C, depends", "C"), ("Not decided yet", "pending"), ("No grade by kind", "no_grade"))]
    # changes
    case = {x["name"].casefold(): c["html_url"] for c in cautions for x in c["sites"]}
    link = lambda name, url: f"[{md(name)}]({url})" + (f" ([caution]({case[name.casefold()]}))" if name.casefold() in case else "")
    if moved:
        L += ["", "## Changed grades", ""] + [f"- {link(n, u)}: {a} → {b}" for n, a, b, u in moved]
    if first:
        L += ["", "## First grades", ""] + fold(len(first), [f"- **{g}**: " + ", ".join(link(n, u) for n, x, u in first if x == g) for g in "ABC" if any(x == g for _, x, _ in first)])
    if new:
        groups = collections.OrderedDict()
        for what, url in new:
            mm = re.match(r"(.+) \((.+?), [^()]*\)$", what)
            groups.setdefault(mm[2] if mm else "Other", []).append(link(mm[1] if mm else what, url))
        L += ["", "## New listings", ""] + fold(len(new), [f"- **{md(g)}** ({len(v)}): " + ", ".join(v) for g, v in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))])
    if other:
        L += ["", "## Other events", ""] + [f"- {k}: {link(w, u)}" for k, w, u in other]
    fresh = [f for f in fakes or [] if q.a.isoformat() <= f["first_seen"][:10] <= q.b.isoformat()]
    if fresh:
        L += ["", "## New fake copies", "", "Never open these. The real address is on our page of the service.", ""]
        L += [f"- `{f['fake_domain']}` imitates {link(f['imitates']['name'], f['imitates']['html_url'])}" for f in fresh]
    L += ["", "---", "", "Counted from the public data of [nokychub.com](https://nokychub.com/stats): the numbers as they were on " + day(datetime.date.fromisoformat(stats["generated"][:10])) + ", the events from the "
          "[changelog](https://nokychub.com/changelog) and the [Zcash feed](https://nokychub.com/zcash/feed.xml). A listing is not a recommendation. Licence: CC BY 4.0.", "", "[All reports](README.md)", "", TAGS]
    os.makedirs(os.path.join(q.out, "charts"), exist_ok=True)
    buf = io.StringIO()
    w = csv.DictWriter(buf, COLS, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(hist + [now])
    out = {f"charts/{q.b}.svg": chart(coins["categories"], day(q.b)), f"{q.b}.md": "\n".join(L) + "\n", "history.csv": buf.getvalue()}
    issues = sorted({f[:-3] for f in os.listdir(q.out) if re.fullmatch(r"\d{4}-\d\d-\d\d\.md", f)} | {q.b.isoformat()}, reverse=True)
    out["README.md"] = "\n".join(['<p align="center"><a href="https://nokychub.com/stats"><img src="../assets/weekly.png" alt="nokychub weekly: Monero vs Zcash. We only count." width="100%"></a></p>', "",
        "Once a week: what changed in the directory and how Monero and Zcash compare. Every sentence is computed from our public data.", "",
        "## Reports", ""] + [f"- [{'Up to ' if i == issues[-1] else 'Week to '}{day(datetime.date.fromisoformat(i))}]({i}.md)" for i in issues] + ["", "## Raw numbers", "",
        "[history.csv](history.csv) has one line per report: use it for your own charts.", "", "[Back to the start](../README.md)", ""])
    for name, text in out.items():
        path = os.path.join(q.out, name)
        with open(path + ".new", "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(path + ".new", path)
    print("wrote", ", ".join(out))


if __name__ == "__main__":
    main()
