#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 nokychub
"""Copy the published stories of nokychub.com/insights into the folder insights/.

Usage: stories.py [--proxy socks5h://127.0.0.1:9050] [--out DIR]
Needs curl. When anything fails, nothing is changed. A story taken back on the site goes away here too.
"""
import argparse, os, re, subprocess, sys

SITE = "https://nokychub.com"


def fetch(path, proxy):
    cmd = ["curl", "-sS", "-m", "60", "--retry", "2", "--max-filesize", "5000000", "-w", "\n%{http_code}"] + (["--proxy", proxy] if proxy else [])
    body, code = subprocess.run(cmd + [SITE + path], check=True, stdout=subprocess.PIPE).stdout.decode("utf-8").rsplit("\n", 1)
    if code != "200":
        sys.exit(f"{path}: answer {code}, nothing was changed")
    return body


def story(slug, proxy):
    text = fetch(f"/insights/{slug}.md", proxy)
    lines = text.split("\n---\n")[0].split("\n## Services in this story")[0].split("\n[← All stories]")[0].rstrip().split("\n")
    title = lines[0]
    if not title.startswith("# "):
        sys.exit(f"{slug}: no title, nothing was changed")
    rest = "\n".join(l for l in lines[1:] if not l.startswith("[Home]")).strip()
    url = f"{SITE}/insights/{slug}"
    lede = rest.split("\n\n")[0]
    m = re.search(r"\b\d{1,2} [A-Z][a-z]{2,8} \d{4}\b", rest)
    page = f"{title}\n\n**[Read it on the site and vote]({url})**\n\n{rest}\n\n---\n\nFrom [nokychub.com]({url}), licence CC BY 4.0. Quotes belong to the services they come from. [All stories](README.md)\n"
    return title[2:], lede, m[0] if m else "", page


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--proxy", default="")
    p.add_argument("--out", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "insights"))
    q = p.parse_args()
    slugs = [s for s in re.findall(r"<loc>https://nokychub\.com/insights/([a-z0-9-]+)</loc>", fetch("/sitemap-pages.xml", q.proxy)) if not s.isdigit()]
    out = {}
    index = ["# Insights", "", "Stories about KYC, no-KYC and the small print between them. The quotes are exact, the numbers are ours, the manners are our own.", ""]
    for s in slugs:
        title, lede, when, out[s + ".md"] = story(s, q.proxy)
        index += [f"## [{title}]({s}.md)", "", lede, "", f"{when} · [read and vote on the site]({SITE}/insights/{s})", ""]
    if out:
        out["README.md"] = "\n".join(index + ["---", "", "#NotEvenYourAge #nokychub · [Back to the start](../README.md)", ""])
        os.makedirs(q.out, exist_ok=True)
    for name in os.listdir(q.out) if os.path.isdir(q.out) else []:
        if name.endswith(".md") and name not in out:
            os.remove(os.path.join(q.out, name))
    for name, text in out.items():
        path = os.path.join(q.out, name)
        with open(path + ".new", "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(path + ".new", path)
    print("stories:", len(slugs))


if __name__ == "__main__":
    main()
