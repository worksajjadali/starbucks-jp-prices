import re, json, urllib.request, urllib.error, time
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"
C={
"KFC":"https://www.kfc.co.jp/menu/","バーガーキング":"https://www.burgerking.co.jp/menu/","はま寿司":"https://www.hama-sushi.co.jp/menu/",
"吉野家":"https://www.yoshinoya.com/menu/","すき家":"https://www.sukiya.jp/menu/","松屋":"https://www.matsuyafoods.co.jp/matsuya/menu/",
"松のや":"https://www.matsuyafoods.co.jp/matsunoya/menu/","ほっともっと":"https://www.hottomotto.com/menu/","日高屋":"https://www.hidakaya.hiday.co.jp/menu/",
"丸亀製麺":"https://jp.marugame.com/menu/","ドトール":"https://www.doutor.co.jp/menu/","山岡家":"https://www.yamaokaya.com/menu/",
"鳥貴族":"https://www.torikizoku.co.jp/menu/","ピザハット":"https://www.pizzahut.jp/menu/","ドミノピザ":"https://www.dominos.jp/menu",
"サーティワン":"https://www.31ice.co.jp/menu/","ミスド":"https://www.misterdonut.jp/menu/","コメダ":"https://www.komeda.co.jp/menu/",
"ゴンチャ":"https://gongcha.co.jp/menu/","スシロー":"https://www.akindo-sushiro.co.jp/menu/","大戸屋":"https://www.ootoya.com/menu/",
"天下一品":"https://www.tenkaippin.co.jp/menu/","ロッテリア":"https://www.zetteria.jp/menu/","銀だこ":"https://www.gindaco.com/menu/",
"星乃珈琲":"https://www.hoshinocoffee.com/menu/","マクドナルド":"https://www.mcdonalds.co.jp/menu/","すかいらーく ジョナサン":"https://www.skylark.co.jp/jonathan/menu/",
"バーミヤン":"https://www.skylark.co.jp/bamiyan/menu/","しゃぶ葉":"https://www.skylark.co.jp/syabu-yo/menu/","ココス":"https://www.cocos-jpn.co.jp/menu/",
"ロイヤルホスト":"https://www.royalhost.jp/menu/","ココイチ":"https://www.ichibanya.co.jp/menu/","一蘭":"https://ichiran.com/menu/","ゆめや":"https://www.yume-ya.jp/menu/",
}
out=[]
for n,u in C.items():
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA,"Accept-Language":"ja"}),timeout=25)
        b=r.read().decode("utf-8","ignore"); fu=r.geturl(); st=r.status
    except urllib.error.HTTPError as e: b="";fu=u;st=e.code
    except Exception as e: b="";fu=u;st=str(e)[:40]
    pr=len(re.findall(r"(?:[¥￥]\s?\d[\d,]{1,5}|\d[\d,]{1,5}\s?円)",b))
    pdf=len(re.findall(r"\.pdf",b,re.I)); nx="__NEXT_DATA__" in b; js=len(re.findall(r"\.json",b))
    out.append(dict(chain=n,status=st,final=fu,bytes=len(b),prices=pr,pdf=pdf,next_data=nx,json_refs=js,ndu=("noscript" in b)))
    print(n,st,len(b),"prices",pr,"pdf",pdf,"nextdata",nx,"json",js,fu if fu!=u else "",flush=True)
    time.sleep(1.5)
json.dump(out,open("data/probe/chains.json","w"),ensure_ascii=False,indent=1)
