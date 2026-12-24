#!/usr/bin/env python3
"""Ελέγχει ποια ρωσικά κανάλια παίζουν και γράφει τα υπόλοιπα στο blocked_ru.txt.

  python scripts/check_live.py && python scripts/build.py live

Να τρέχει από υπολογιστή στη χώρα του χρήστη (όχι από GitHub: άλλα κανάλια κλειδώνουν εκεί).
Ελέγχει κάθε φορά ΟΛΗ την πηγή, άρα όσα επανέλθουν ξαναμπαίνουν μόνα τους.
"""
import collections
import concurrent.futures as cf
import gzip
import os
import re
import ssl
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402

UA = "Mozilla/5.0 (Linux; Android) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"  # όπως η εφαρμογή
NOVERIFY = ssl.create_default_context()
NOVERIFY.check_hostname = False
NOVERIFY.verify_mode = ssl.CERT_NONE


def fetch(url, headers, timeout, ctx):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **headers})
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        b = r.read(60000)
        if b[:2] == b"\x1f\x8b":
            b = gzip.decompress(b)
        return r.geturl(), b


def check(entry, timeout, ctx=None):
    """'ok' ή ο λόγος που δεν παίζει. Κατεβαίνει λίστα -> ποιότητα -> κομμάτι βίντεο."""
    headers = {}
    for l in entry[1:-1]:
        if l.startswith("#EXTVLCOPT:http-user-agent="):
            headers["User-Agent"] = l.split("=", 1)[1]
        elif l.startswith("#EXTVLCOPT:http-referrer="):
            headers["Referer"] = l.split("=", 1)[1]
    url = entry[-1]
    try:
        for _ in range(3):
            final, b = fetch(url, headers, timeout, ctx)
            if b"#EXTM3U" not in b[:200]:
                bad = not b or b"<html" in b[:500].lower()
                return "όχι βίντεο" if bad else "ok"
            uris = [x for x in b.decode("utf-8", "replace").splitlines() if x.strip() and x[0] != "#"]
            if not uris:
                return "άδεια λίστα"
            url = urllib.parse.urljoin(final, uris[0] if b"STREAM-INF" in b else uris[-1])
        return "ok"
    except Exception as e:  # noqa: BLE001
        s = re.sub(r"\s+", " ", str(e))
        # Τα Windows δεν έχουν πάντα όλα τα πιστοποιητικά· ληγμένο ή ξένο όμως δεν παίζει ούτε στο κινητό
        if ctx is None and "CERTIFICATE" in s and "expired" not in s and "mismatch" not in s:
            return check(entry, timeout, NOVERIFY)
        return s[:70]


def main():
    src = next(s for g, s, _ in build.LIVE_SOURCES if g == "Ρωσία")
    entries = {e[-1]: e for e in build.m3u_entries(build.get(src)[0])}
    res = {}
    for timeout in (7, 12, 12):  # τρεις ευκαιρίες, για να μην κοπεί κανάλι που απλώς άργησε
        todo = [e for u, e in entries.items() if res.get(u) != "ok"]
        with cf.ThreadPoolExecutor(32) as ex:
            for e, r in zip(todo, ex.map(lambda e: check(e, timeout), todo)):
                res[e[-1]] = r
        print(f"  έλεγχος {len(todo)}: παίζουν {sum(r == 'ok' for r in res.values())}/{len(entries)}", flush=True)
    bad = {u: r for u, r in res.items() if r != "ok"}
    if len(bad) > len(entries) * 0.7:
        sys.exit("Πάρα πολλά δεν απαντούν - μάλλον φταίει η σύνδεση. Δεν αλλάζω τίποτα.")
    with open(os.path.join(build.ROOT, build.BLOCKED_FILE), "w", encoding="utf-8", newline="\n") as f:
        f.write("# Κανάλια που δεν παίζουν (από scripts/check_live.py). Δεν μπαίνουν στο live.m3u.\n")
        for u, r in bad.items():
            f.write(f"# {entries[u][0].rsplit(',', 1)[-1]} | {r}\n{u}\n")
    print(collections.Counter(bad.values()).most_common(12))


if __name__ == "__main__":
    main()
