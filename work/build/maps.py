"""지역 채집 지도 (MH2 DB Maps 를 옮김). MHG 는 계절이 없고 등급이 하위・상위・G급・훈련"""
import re
from common import *

RANKS = [("itemsLow", "마을・하위"), ("itemsHigh", "상위"), ("itemsG", "G급"), ("itemsTraining", "훈련")]
KIND_GROUP = ["소비 아이템", "소재 아이템", "기타"]
def kind_group(nm):
    if re.search("양봉|벌집|낚시|버섯|^풀$|씨앗|열매|선인장|덤불|관목|덩굴|담쟁이|꽃|^실$|^씨$", nm): return 0
    if re.search("광석|곤충|벌레|뼈|알|둥지|배설물|자갈|거미|사체|화석|원석", nm): return 1
    return 2

EMO = {"forest-and-hills": "🌳", "jungle": "🌴", "desert": "🏜️", "swamp": "🌫️", "volcano": "🌋", "fort": "🛡️", "castle-schrade": "🏰"}

def items(lst): return [[Tk(S(d, "japanese"), "map"), int(d["percent"]) if str(d.get("percent", "")).isdigit() else 0] for d in lst or []]

def pt_js(nm, icon, zone, no, mname, spot):
    r = {}
    for i, (k, _) in enumerate(RANKS):
        if spot.get(k):
            cnt = spot.get("countTraining", 0) if k == "itemsTraining" else 0
            r[i] = [cnt, items(spot[k])]
    return {"n": nm, "i": icon, "z": zone, "no": no, "m": mname, "r": r}

def build():
    data = load("maps")
    kinds, kind_icon = [], {}
    mp = {}; body = ""; regions = []
    for loc in data:
        slug = Slug(S(loc, "name")); lname = Tk(S(loc, "japanese"), "map")
        regions.append((f"loc-{slug}", lname, EMO.get(slug, "")))
        body += f'<section class="grp loc' + (" off" if len(regions) > 1 else "") + f'" id="loc-{slug}"><h2>{EMO.get(slug, "")} {H(lname)} <span class="ja">{H(S(loc,"japanese"))}</span></h2>\n'
        spots = [(S(z, "zoneJapanese"), sp) for z in loc.get("zones", []) for sp in z.get("spots", [])]
        drawn = [x for x in spots if "spotName" not in x[1]]
        hidden = [x for x in spots if "spotName" in x[1]]
        body += f'<div class="variant" data-v="0" data-t="" id="{slug}"><div class="mapwrap"><div class="mapview"><div class="mapbox big"><img src="images/maps/{H(S(loc,"image"))}.gif" alt="{H(lname)} 지도">'
        for i, ic in enumerate(loc.get("icons", [])):
            nm = Tk(S(ic, "japanese"), "map") or "기타"
            if nm not in kind_icon: kinds.append(nm); kind_icon[nm] = S(ic, "icon")
            pid = f"{slug}-{i+1}"; has = i < len(drawn)
            body += (f'<button type="button" class="pt' + ("" if has else " nodata") + f'" data-p="{pid}" data-k="{kinds.index(nm)}" style="left:{ic["x"]}%;top:{ic["y"]}%" title="'
                     + (f"{i+1}. " if has else "") + f'{H(nm)}">{IcoCls(S(ic,"icon"))}' + (f"<b>{i+1}</b>" if has else "") + "</button>")
            if has: mp[pid] = pt_js(nm, S(ic, "icon"), Tk(drawn[i][0], "map"), i + 1, lname, drawn[i][1])
        body += '</div></div><div class="mapside"><div class="mapcount"></div>'
        if hidden:
            body += '<div class="extra"><b>지도에 위치가 없는 포인트</b><span class="meta"> (숨은 에리어)</span><div>'
            for e, (z, sp) in enumerate(hidden, 1):
                pid = f"{slug}-x{e}"; nm = Tk(S(sp, "spotJapanese"), "map")
                body += f'<button type="button" class="xpt" data-p="{pid}">{IcoCls(S(sp,"spotIcon"))}{H(nm)}</button>'
                mp[pid] = pt_js(nm, S(sp, "spotIcon"), Tk(z, "map"), 0, lname, sp)
            body += "</div></div>"
        body += "</div></div></div>\n</section>\n"
    s = head("maps.html", "채집 지도", "지도에 표시된 아이콘을 클릭하면 해당 채집 포인트에서 획득할 수 있는 아이템과 채집 확률을 확인할 수 있습니다.<br>등급(하위・상위・G급・훈련)과 포인트 종류를 선택한 뒤 아이템 이름을 입력하면,<br>해당 아이템을 채집할 수 있는 포인트만 강조 표시됩니다.")
    s += '<div class="mregion">' + "".join(f'<button type="button" class="rg' + (" on" if i == 0 else "") + f'" data-loc="{g}"><span class="emo" style="font-size:26px;line-height:1.2">{e}</span><span>{H(n)}</span><i class="hitn"></i></button>' for i, (g, n, e) in enumerate(regions)) + "</div>\n"
    s += '<div class="mfilter"><div class="mrow"><span class="mlab">등급</span>' + "".join(f'<button type="button" class="mchip rk' + (" on" if i == 0 else "") + f'" data-r="{i}">{n}</button>' for i, (_, n) in enumerate(RANKS)) + "</div>"
    s += '<div class="mrow"><span class="mlab">종류</span><button type="button" class="mchip all" data-all="1">모두 켜기</button><button type="button" class="mchip all" data-all="0">모두 끄기</button></div>'
    for gi in range(3):
        ks = [(k, i) for i, k in enumerate(kinds) if kind_group(k) == gi]
        if not ks: continue
        s += f'<div class="mrow kgrp"><button type="button" class="mchip grp on" data-grp="{gi}">{KIND_GROUP[gi]}</button><span class="kinds">'
        s += "".join(f'<label class="mchip kd on" data-grp="{gi}"><input type="checkbox" data-k="{i}" checked>{IcoCls(kind_icon[k])}{H(k)}</label>' for k, i in ks) + "</span></div>"
    s += '<div class="mrow"><span class="mlab">확대</span><button type="button" class="mchip zm" data-z="-">－</button><input id="mzoom" type="range" min="100" max="300" step="25" value="100"><button type="button" class="mchip zm" data-z="+">＋</button><span id="mzv">100%</span><button type="button" class="mchip zm" data-z="0">원래대로</button><span class="meta">확대하면 지도를 끌어서 옮길 수 있습니다</span></div>'
    s += '<div class="mrow"><span class="mlab">아이템</span><input id="mq" type="search" placeholder="아이템 이름 (예: 철광석, 벌꿀, 대지의 결정)" autocomplete="off"><span id="mqn"></span></div></div>\n'
    s += body + Popup(False)
    s += "<script>window.MP=" + Js(mp) + ";window.MPR=" + Js([n for _, n in RANKS]) + ';window.MPS=["확률"];</script>\n'
    write("maps.html", s + foot())
