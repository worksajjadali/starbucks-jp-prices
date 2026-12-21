import json, urllib.request, urllib.error
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"
def g(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA,"Referer":"https://menu.starbucks.co.jp/","Accept":"application/json"}),timeout=30)
        return r.status, r.read().decode()[:700]
    except urllib.error.HTTPError as e: return e.code, e.read().decode()[:200]
    except Exception as e: return "ERR", str(e)
B="https://menu.starbucks.co.jp"
tests=[B+"/api/v1/list?limit=100&category_code=beverage&offset=100",
 B+"/api/v1/list?limit=100&category_code=beverage&page=2",
 B+"/api/v1/list?limit=100&category_code=beverage&start=100",
 B+"/api/v1/list?limit=250&category_code=beverage",
 B+"/skus/user-info?jan_codes%5B%5D=4524785000025&type=item",
 B+"/api/v1/item/4524785000025", B+"/api/v1/items/4524785000025", B+"/api/v1/sku/4524785000025",
 B+"/api/v1/list?limit=100&category_code=food", B+"/api/v1/list?limit=100&category_code=whole-bean",
 B+"/api/v1/list?limit=100",
 "https://d3vgbguy0yofad.cloudfront.net/common/json/header/os_header_productList.json"]
for u in tests:
    s,b=g(u); print(s,u[-90:]); print("   ",b.replace("\n"," ")[:600],flush=True)
