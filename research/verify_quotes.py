"""Check an agent's venue prices against the pages it cites (for agents whose output is not yet trusted).

    python -I verify_quotes.py TASK DLDIR

For every venue in patches/TASK/*.json: fetch its "fetched" URL (else "url") with plain curl into DLDIR (a fresh
folder for untrusted downloads), extract the text (pdftotext for PDFs, tags stripped for HTML), and report whether the
venue's price appears in the text (formats 6.5 / 6.50 / 6,50) and whether the start of its "quote" appears. A page that
needs JavaScript shows as "no text"; those prices are checked by hand or left out.
"""
import glob
import hashlib
import html
import json
import os
import re
import subprocess
import sys

SP = os.path.dirname(os.path.abspath(__file__))  # no local imports: this script runs with -I (untrusted downloads)
task, dl = sys.argv[1], sys.argv[2]
os.makedirs(dl, exist_ok=True)


def fetch(url):
    """Download once into dl; return the extracted text ('' when nothing usable)."""
    f = os.path.join(dl, hashlib.sha1(url.encode()).hexdigest()[:16])
    if not os.path.exists(f):
        subprocess.run(["C:/Windows/System32/curl.exe", "-sL", "-m", "40", "-o", f, url], capture_output=True)
    if not os.path.exists(f):
        return ""
    raw = open(f, "rb").read()
    if raw[:4] == b"%PDF":
        r = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True)
        return r.stdout.decode("utf-8", "replace")
    t = raw.decode("utf-8", "replace")
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
    return html.unescape(re.sub(r"<[^>]+>", " ", t))


def forms(p):
    """Printed forms of a price: 6.5 -> {'6.5', '6.50', '6,50', '6,5'}; 14 -> {'14', '14.00', '14,00'}."""
    out = {f"{p:.2f}", f"{p:.2f}".replace(".", ",")}
    if float(p).is_integer():
        out |= {str(int(p))}
    else:
        out |= {f"{p:g}", f"{p:g}".replace(".", ",")}
    return out


def found(num, txt):
    """True when a printed number (e.g. '5.80', '22', '7,50') appears in the page text as a whole number token."""
    p = float(num.replace(",", "."))
    return any(re.search(rf"(?<![\d.,]){re.escape(s)}(?![\d])", txt) for s in forms(p))


tot = ok = 0
for fp in sorted(glob.glob(f"{SP}/patches/{task}/*.json")):
    d = json.load(open(fp, encoding="utf-8"))
    for ch in d["cells"]:
        c = ch["cell"]
        print(f"{d['place']} {ch['path'].split('.')[-1]} = {c.get('value')}")
        for v in c.get("venues") or []:
            url = v.get("fetched") or v.get("url") or ""
            txt = re.sub(r"\s+", " ", fetch(url)) if url.startswith("http") else ""
            quote = str(v.get("quote") or "")
            # prices printed in the quote: numbers with a currency sign or decimals, not sizes or strengths
            nums = [m for m in re.findall(r"(?:[$€£₪]|CHF|kr|zł)?\s?(\d{1,4}(?:[.,]\d{1,2})?)(?!\s?(?:%|oz|ml|cl|l\b|L\b|cm|g\b|″|\"|-inch|inch))", quote)
                    if not re.fullmatch(r"\d", m) or re.search(rf"[$€£]\s?{re.escape(m)}\b|{re.escape(m)}\s?(?:€|kr|zł|Kč)", quote)]
            hits = [n for n in nums if txt and found(n, txt)]
            tot += 1
            good = bool(nums) and len(hits) == len(nums)
            ok += good
            state = ("no text" if not txt.strip() else "image/none" if quote.startswith("read from the menu image")
                     else "ALL FOUND" if good else f"found {len(hits)}/{len(nums)}")
            print(f"   {state:12} | {v.get('name', '')[:30]:30} | quote: {quote[:80]} | {url[:70]}")
print(f"{ok}/{tot} venues: every price in the quote found on the cited page")
