#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 nokychub
"""Refresh data/ from the public API of nokychub.com.

Usage: update.py [--proxy socks5h://127.0.0.1:9050]
Needs curl. A file is rewritten only when something other than its "generated" time changed.
Every file is fetched and checked before the first one is written, so a failed run changes nothing.
"""
import csv, io, json, os, re, subprocess, sys

API = "https://nokychub.com/api/v1/"
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
LISTS = {"scams": 1, "cautions": 0, "delisted": 1, "services": 50, "fake-copies": 1, "open-data-scams": 0}  # file: fewest entries we accept


def fetch(name, proxy):
    cmd = ["curl", "-fsS", "-m", "60", "--retry", "2", "--max-filesize", "20000000"]
    if proxy:
        cmd += ["--proxy", proxy]
    return subprocess.run(cmd + [API + name], check=True, stdout=subprocess.PIPE).stdout.decode("utf-8")


def cell(v):  # no spreadsheet formulas from text we quote
    v = "" if v is None else str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def main():
    proxy = sys.argv[2] if len(sys.argv) == 3 and sys.argv[1] == "--proxy" else ""
    out = {}
    for name, least in LISTS.items():
        doc = json.loads(fetch(name + ".json", proxy))
        rows = doc.get("records" if name == "open-data-scams" else name.replace("-", "_"))
        if not isinstance(rows, list) or len(rows) < least or doc.get("count") != len(rows):
            sys.exit(f"{name}.json looks wrong, nothing was changed")
        path = os.path.join(DATA, name + ".json")
        try:
            with open(path, encoding="utf-8") as f:
                old = json.load(f)
        except (OSError, ValueError):
            old = {}
        if {**old, "generated": ""} != {**doc, "generated": ""}:
            out[name + ".json"] = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
        if name == "scams":
            buf = io.StringIO()
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(["domain", "name", "report", "first_reported", "sources", "details"])
            for s in sorted(rows, key=lambda s: s["slug"]):
                for d in sorted(s["reported_domains"]):
                    w.writerow(map(cell, [d, s["name"], s["kind_label"], s["reported_at"], " ".join(x["url"] for x in s["sources"]), s["html_url"]]))
            out["scam-domains.csv"] = buf.getvalue()
        if name == "fake-copies":
            if not all(re.fullmatch(r"(?:[a-z0-9-]{1,63}\.)+[a-z0-9-]{2,63}", c["fake_domain"]) for c in rows):
                sys.exit("fake-copies.json has something that is no domain, nothing was changed")
            buf = io.StringIO()
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(["fake_domain", "imitates", "real_service", "first_seen"])
            for c in sorted(rows, key=lambda c: c["fake_domain"]):
                w.writerow(map(cell, [c["fake_domain"], c["imitates"]["name"], c["imitates"]["html_url"], c["first_seen"]]))
            out["fake-copies.csv"] = buf.getvalue()
            out["fake-copies-hosts.txt"] = "".join([
                "# Fake copies of services, checked by nokychub.com. Block list in hosts format.\n# Licence: CC BY 4.0. Source: https://nokychub.com/fake-copies\n"]
                + [f"0.0.0.0 {h}\n" for d in sorted(c["fake_domain"] for c in rows) for h in ([d] if d.startswith("www.") else [d, "www." + d])])
    table = fetch("services.csv", proxy)
    if not table.lstrip("\ufeff").startswith("slug,name,"):
        sys.exit("services.csv looks wrong, nothing was changed")
    out["services.csv"] = table.replace("\r\n", "\n")
    os.makedirs(DATA, exist_ok=True)
    for name, text in out.items():
        path = os.path.join(DATA, name)
        with open(path + ".new", "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(path + ".new", path)
    print("checked", ", ".join(sorted(out)))


if __name__ == "__main__":
    main()
