"""Starbucks Japan price collector (plain HTTP; no browser needed if the API answers)."""
import csv, json, os, sys, time, urllib.request, urllib.parse

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
CATS = ["beverage", "drip", "espresso", "frappuccino", "tea", "beverage-others", "arriviamo"]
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
    for c in CATS:
        url = f"https://menu.starbucks.co.jp/api/v1/list?limit=100&category_code={c}"
        try:
            j = get(url, "https://menu.starbucks.co.jp/")
        except Exception as e:
            print("FAIL", c, e); continue
        json.dump(j, open(f"{RAW}/list_{c}.json", "w"), ensure_ascii=False, indent=1)
        items = j.get("item", [])
        print(c, "count", j.get("count"), "got", len(items), flush=True)
        for it in items:
            r = rows.setdefault(it["item_code"], flat(it)); r.setdefault("categories", [])
            r["categories"] = sorted(set(r["categories"]) | {c}) if isinstance(r["categories"], list) else r["categories"]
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
    cols = sorted({k for r in rows.values() for k in r})
    with open("data/prices.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for r in rows.values():
            r = dict(r); r["categories"] = "|".join(r["categories"]); w.writerow(r)
    print("items", len(rows))
    if not rows: sys.exit(1)

main()
