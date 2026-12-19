"""Review eating-out patches: venue count, spread, delivery domains, old -> new.  usage: review_eat.py TASK"""
import glob, json, re, sys
DELIV = re.compile(r"ubereats|doordash|grubhub|postmates|seamless|just-eat|justeat|deliveroo|wolt\.com|glovo|foodora|bolt\.eu|lieferando|thuisbezorgd|takeaway\.com|10bis|skipthedishes|menulog|toasttab\.com/.*/order", re.I)
from paths import ROOT
till = json.load(open(f"{ROOT}/data/domains/till.json", encoding="utf-8"))["places"]
issues = 0
for f in sorted(glob.glob(f"patches/{sys.argv[1]}/*.json")):
    d = json.load(open(f, encoding="utf-8"))
    for ch in d["cells"]:
        c = ch.get("cell") or {}
        sku = ch["path"].split(".")[-1]
        old = (till.get(d["place"], {}).get("skus", {}).get(sku) or {}).get("value")
        vs = c.get("venues") or []
        prices = [v.get("price") for v in vs if isinstance(v.get("price"), (int, float))]
        names = [str(v.get("name", "")).split(",")[0][:22] for v in vs]
        bad = [u for u in [c.get("source"), c.get("url")] + [v.get("url") for v in vs] if u and DELIV.search(str(u))]
        spread = (max(prices) / min(prices)) if len(prices) > 1 and min(prices) > 0 else None
        flag = []
        if bad: flag.append("DELIVERY URL")
        if len(vs) < 3 and sku != "big_mac": flag.append(f"{len(vs)} venue(s)")
        if spread and spread > 2.2: flag.append(f"spread x{spread:.1f}")
        if not ch.get("_why"): flag.append("no _why")
        if flag: issues += 1
        print(f"{d['place']:24} {sku:17} {old!s:>7} -> {c.get('value')!s:7} {c.get('currency','')}  {'; '.join(names)}  {' | '.join(flag)}")
print("cells with flags:", issues)
