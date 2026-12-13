"""아이템"""
from common import *

CATS = [("회복・보조", "green-icon jar-icon", {"jar", "meat", "honey", "spit", "smoke", "powder"}),
        ("전투・도구", "red-icon barrel-bomb-icon", {"bomb", "barrel-bomb", "barrel", "trap", "shot", "knife", "flute", "whetstone", "pick", "bugnet", "binoculars", "tools", "map", "web"}),
        ("소재", "white-icon claw-icon", {"scale", "claw", "hide", "bone", "stone", "coin", "ticket", "egg", "mystery"}),
        ("채집・기타", "white-icon book-icon", None)]

def cat_of(it):
    kind = (S(it, "icon").split() + ["", ""])[1].replace("-icon", "")
    for i, (_, _, ks) in enumerate(CATS):
        if ks and kind in ks: return i
    return 3

def link_list(lst):
    return " · ".join(ILink(S(x, "japanese"), IcoCls(S(x, "icon")) + T(S(x, "japanese"))) for x in lst)

def info(it):
    out = []
    if S(it, "details"): out.append(P(S(it, "details")))
    if S(it, "acquireSpecial"): out.append('<span class="tk">입수:</span> ' + P(S(it, "acquireSpecial")))
    elif isinstance(it.get("acquire"), str): out.append('<span class="tk">입수:</span> ' + P(S(it, "acquire")))
    if it.get("shops"):
        out.append('<span class="tk">상점 구매:</span> ' + " · ".join(T(S(s, "japanese"), "shop") + " " + Money(S(s, "price")) for s in it["shops"]))
    if it.get("comboForItem"):
        out.append('<span class="tk">조합:</span> ' + " + ".join(ILink(S(x, "japanese"), IcoCls(S(x, "icon")) + T(S(x, "japanese"))) for x in it["comboForItem"]))
    if it.get("alchemyForItem"):
        out.append('<span class="tk">조합(연금술):</span> ' + " + ".join(ILink(S(x, "japanese"), T(S(x, "japanese"))) for x in it["alchemyForItem"]))
    if it.get("tradesForItem"):
        out.append('<span class="tk">교역:</span> ' + " / ".join(T(S(t, "japanese")) + ": " + link_list(t.get("items", [])) for t in it["tradesForItem"]))
    if it.get("gatheringLocations"):
        g = []
        for loc in it["gatheringLocations"]:
            zs = ", ".join(T(S(z, "japanese"), "zone") for z in loc.get("zones", []))
            g.append(f'<a class="xlink" href="maps.html#loc-{Slug(S(loc,"name"))}">{T(S(loc,"japanese"))}</a> ({zs})')
        out.append('<span class="tk">채집:</span> <div class="drop">' + "<br>".join(g) + "</div>")
    if it.get("carves"):
        c = []
        for m in it["carves"][:12]:
            ranks = []
            for r in m.get("carves", []):
                srcs = ", ".join(T(S(sx, "bodyJapanese"), "part") + f' {H(S(sx,"percent"))}%' for sx in r.get("sources", []))
                ranks.append(T(S(r, "rankJapanese")) + " " + srcs)
            c.append(MLink(S(m, "japanese"), "<b>" + T(S(m, "japanese")) + "</b>") + ": " + " / ".join(ranks))
        out.append('<span class="tk">몬스터 소재:</span> <div class="drop">' + "<br>".join(c) + (" …" if len(it["carves"]) > 12 else "") + "</div>")
    if it.get("questRewards"):
        q = []
        for grp in it["questRewards"]:
            for x in grp.get("quests", [])[:6]:
                q.append(f'{H(S(x,"stars")).replace("&amp;starf;","★")} {T(S(x,"japanese"),"quest")} <span class="meta">{H(S(x,"percent"))}%</span>')
        out.append('<span class="tk">퀘스트 보수:</span> <div class="drop">' + " · ".join(q[:10]) + (" …" if len(q) > 10 else "") + "</div>")
    if it.get("combosUsingItem"):
        out.append('<span class="tk">이걸로 조합:</span> ' + link_list(it["combosUsingItem"]))
    uses = []
    for grp in it.get("weapons", []) or []:
        uses += [f'{IcoCls(S(grp,"icon"))}{T(S(w,"japanese"))}' for w in grp.get("weapons", [])]
    for grp in it.get("armor", []) or []:
        uses += [f'{IcoCls(S(grp,"icon"))}{T(S(w,"japanese"))}' for w in grp.get("armor", [])]
    if uses:
        out.append(f'<details class="ups"><summary>이 소재로 만드는 장비 {len(uses)}개</summary><div class="drop">' + " · ".join(uses) + "</div></details>")
    return "<br>".join(out)

def build():
    data = [it for it in load("items") if not it.get("hide")]
    s = head("items.html", "아이템", "용도에 따라 탭을 구분했습니다. 「게임 설명」에는 한글 패치 문장을 수록했으며, 오른쪽 탭에는 효과・상점・조합・채집・몬스터 소재・퀘스트 보수 정보를 정리했습니다. 검색하면 모든 탭의 내용을 한 번에 찾을 수 있습니다.", True)
    cats = {i: [] for i in range(4)}
    for it in data: cats[cat_of(it)].append(it)
    s += '<div class="vtabs ctabs">' + "".join(TabBtn("data-c", i, f'<i class="ico {ic}"></i>{n} <span class="cnt">{len(cats[i])}</span>') for i, (n, ic, _) in enumerate(CATS)) + "</div>\n"
    for i, (n, ic, _) in enumerate(CATS):
        s += f'<section class="grp ccat{Off(i)}" data-c="{i}"><h2><i class="ico big {ic}"></i>{n}</h2>\n'
        s += Cols("ft items", 900, [17, 4, 4, 6, 6, 22, 41], "이름", "레어", "최대", "매입", "매각", "게임 설명", "효과・입수")
        for it in cats[i]:
            name = IcoCls(S(it, "icon")) + "<b>" + TJ(S(it, "japanese"), "", "item") + "</b>"
            if it.get("account"): name += '<div class="note">계정 아이템</div>'
            if it.get("supply"): name += '<div class="note">지급품 전용</div>'
            desc = T(S(it, "descriptionJapanese"), "item-desc") if S(it, "descriptionJapanese") else P(S(it, "description"))
            s += Tr(name, Rar(S(it, "rarity")), Num(S(it, "maxStack")), Money(S(it, "buy")) if S(it, "buy") not in ("", "0") else "-", Money(S(it, "sell")), desc, info(it), attrs=f' id="item-{S(it,"index")}"')
        s += TEND + "</section>\n"
    write("items.html", s + foot())
