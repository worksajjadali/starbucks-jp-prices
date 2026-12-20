"""Discovery run: find where prices come from. Output goes to data/discovery/."""
import json, os, re, sys, time
from playwright.sync_api import sync_playwright

OUT = "data/discovery"
os.makedirs(OUT, exist_ok=True)
CATS = ["", "drip/", "espresso/", "frappuccino/", "tea/", "beverage-others/", "arriviamo/"]
BASE = "https://product.starbucks.co.jp/beverage/"
SAMPLES = ["4524785657397"]  # known: Tall 790
log = []

def run():
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(locale="ja-JP", user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"))
        page = ctx.new_page()
        seen = []
        def on_resp(r):
            try:
                ct = r.headers.get("content-type", "")
                u = r.url
                if "json" in ct or "/api" in u or "price" in u.lower():
                    body = ""
                    try: body = r.text()[:400]
                    except Exception: pass
                    seen.append({"url": u, "status": r.status, "ct": ct, "head": body})
            except Exception as e:
                seen.append({"err": str(e)})
        page.on("response", on_resp)

        def visit(url, tag):
            seen.clear()
            t = time.time()
            resp = page.goto(url, wait_until="networkidle", timeout=60000)
            for _ in range(6):
                page.mouse.wheel(0, 4000); page.wait_for_timeout(500)
            text = page.inner_text("body")
            links = page.eval_on_selector_all("a", "els=>els.map(e=>[e.href,e.innerText.trim().slice(0,80)])")
            prices = re.findall(r"¥\s?[\d,]+(?:\s?[〜~]\s?¥?\s?[\d,]+)?", text)
            info = {"url": url, "status": resp.status if resp else None, "secs": round(time.time()-t,1),
                    "text_len": len(text), "price_hits": len(prices), "link_count": len(links),
                    "menu_links": sum(1 for l in links if "menu.starbucks.co.jp/" in l[0])}
            log.append(info)
            open(f"{OUT}/{tag}.txt", "w").write(text[:60000])
            json.dump(links[:400], open(f"{OUT}/{tag}_links.json", "w"), ensure_ascii=False)
            json.dump(list(seen), open(f"{OUT}/{tag}_net.json", "w"), ensure_ascii=False, indent=1)
            print(info, "net_json:", len(seen), flush=True)

        for c in CATS:
            visit(BASE + c, "cat_" + (c.strip("/") or "root"))
        for j in SAMPLES:
            visit(f"https://menu.starbucks.co.jp/{j}", "item_" + j)
        b.close()
    json.dump(log, open(f"{OUT}/summary.json", "w"), indent=1)

run()
