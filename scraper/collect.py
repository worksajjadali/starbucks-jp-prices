"""Starbucks Japan price collector (plain HTTP; no browser needed if the API answers)."""
import csv, json, os, sys, time, urllib.request, urllib.parse

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
CATS = ["beverage", "food", "beans"]  # beverage covers all drinks; sub-categories are tags of it
SUBCATS = ["drip", "espresso", "frappuccino", "tea", "beverage-others", "arriviamo"]
RAW = "data/raw"; os.makedirs(RAW, exist_ok=True)

def get(url, referer="https://product.starbucks.co.jp/"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": referer,
                                               "Accept": "application/json, */*", "Accept-Language": "ja,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))

def flat(d, p=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict): out.update(flat(v, f"{p}{k}."))
        elif isinstance(v, (str, int, float, bool)) or v is None: out[p + k] = v
        else: out[p + k] = json.dumps(v, ensure_ascii=False)
    return out

def main():
    rows = {}
    def pull(c):
        got, start = [], 0
        while True:
            j = get(f"https://menu.starbucks.co.jp/api/v1/list?limit=100&category_code={c}&start={start}", "https://menu.starbucks.co.jp/")
            items = j.get("item", []); got += items
            if start == 0: json.dump(j, open(f"{RAW}/list_{c}.json", "w"), ensure_ascii=False, indent=1)
            start += 100
            if not items or start >= j.get("count", 0): return got, j.get("count", 0)
            time.sleep(2)
    for c in CATS + SUBCATS:
        try: items, n = pull(c)
        except Exception as e:
            print("FAIL", c, e); continue
        print(c, "count", n, "got", len(items), flush=True)
        for it in items:
            r = rows.setdefault(it["item_code"], flat(it)); r.setdefault("categories", [])
            r["categories"] = sorted(set(r["categories"]) | {c})
        time.sleep(2)
    # catalogue (names JP/EN, JAN) for reference
    try:
        cat = get("https://product.starbucks.co.jp/search/all.json?lang=en")
        json.dump(cat, open(f"{RAW}/catalogue.json", "w"), ensure_ascii=False)
        print("catalogue rows", len(cat) if isinstance(cat, list) else type(cat))
    except Exception as e:
        print("catalogue FAIL", e)
    # one customize file for size-level price structure
    try:
        first = next(iter(rows))
        j = get(f"https://product.starbucks.co.jp/item/data/customize/{first}.json")
        json.dump(j, open(f"{RAW}/customize_sample_{first}.json", "w"), ensure_ascii=False, indent=1)
    except Exception as e:
        print("customize FAIL", e)
    prev = {}
    if os.path.exists("data/prices.csv"):
        prev = {r["item_code"]: r for r in csv.DictReader(open("data/prices.csv", encoding="utf-8"))}
    if prev:
        if len(rows) < 0.8 * len(prev): print("REJECT: item count fell", len(prev), "->", len(rows)); sys.exit(2)
        bad = [k for k, r in rows.items() if not (50 <= (r.get("price_in_vat") or 0) <= 20000)]
        if len(bad) > 5: print("REJECT: out-of-range prices", bad[:5]); sys.exit(2)
        ch = sum(1 for k, r in rows.items() if k in prev and str(prev[k]["price_in_vat"]) != str(r["price_in_vat"]))
        print("price changes:", ch, "new:", len(set(rows) - set(prev)), "gone:", len(set(prev) - set(rows)))
    cols = sorted({k for r in rows.values() for k in r})
    with open("data/prices.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for r in rows.values():
            r = dict(r); r["categories"] = "|".join(r["categories"]); w.writerow(r)
    print("items", len(rows))
    if not rows: sys.exit(1)

main()
