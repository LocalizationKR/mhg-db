"""식사 (MHG: 미나가르데 숙소 방 등급별 주방 아이루)"""
from common import *

CATS = [("meat", "고기"), ("vegetable", "채소"), ("seafood", "해산물"), ("grain", "곡류"), ("oil", "조미료"), ("dairy", "유제품"), ("liquor", "주류")]

CAT_EN = {"Meat": "고기", "Vegetable": "채소", "Seafood": "해산물", "Grain": "곡류", "Oil": "조미료", "Dairy": "유제품", "Liquor": "주류"}

CATK = {"Meat": "meat", "Vegetable": "vegetable", "Seafood": "seafood", "Grain": "grain", "Oil": "oil", "Dairy": "dairy", "Liquor": "liquor"}

def fx(res_ja):
    if not res_ja or res_ja == "なし": return '<span class="meta">효과 없음</span>'
    out = []
    for part in res_ja.split("、"):
        k = Tk(part, "meal-fx"); neg = "－" in part
        out.append(f'<span class="fx {"neg" if neg else "pos"}">{H(k)}</span>')
    return " ".join(out)

def rank_of(res_ja):
    if not res_ja or res_ja == "なし": return 2
    neg = "－" in res_ja; pos = "＋" in res_ja
    return 0 if pos and not neg else 1 if pos else 3

def slug(j): return "ing-" + "".join(f"{ord(c):x}" for c in j)

def room_name(r): return T(S(r, "japanese"))

def build():
    data = load("meals")
    s = head("meals.html", "식재료 조합", "집회소 숙소의 등급(방 등급)에 따라 주방 아이루가 사용하는 식재료가 달라집니다", True)
    s += '<div class="gtabs seas" data-g="room">'
    for i, r in enumerate(data):
        s += TabBtn("data-t", i, IcoCls(S(r, "icon")) + T(S(r, "japanese")) + (f' <span class="cnt">HR{H(S(r,"rank"))} 이상 부터</span>' if S(r, "rank") not in ("", "0") else ' <span class="cnt">처음부터</span>'))
    s += "</div>\n"
    for i, r in enumerate(data):
        s += f'<section class="grp gpanel{Off(i)}" data-g="room" data-t="{i}"><h2>{IcoCls(S(r,"icon"), " big")}{TJ(S(r,"japanese"))} <span class="meta">' + (f'HR{H(S(r,"rank"))} 이상 부터' if S(r, "rank") not in ("", "0") else "처음부터") + "</span></h2>\n"
        s += "<h3>식재료 <a class=\"meta\" href=\"#ing-index\">📍 얻는 곳 보기</a></h3>" + Table("ft meals", "종류", "식재료")
        for k, n in CATS:
            ings = r.get(k) or []
            s += Tr(f'<b id="r{i}-{k}">{n}</b>', '<span class="plus">·</span>'.join(f'<span class="ing"><a href="#{slug(S(x,"j"))}" title="이 식재료가 나오는 방 보기">{TJ(S(x,"j"), where="meal")}</a></span>' for x in ings) or "-")
        s += TEND
        s += "<h3>조합 효과</h3>" + Table("ft meals", "식재료 종류", "효과")
        for c in sorted(r.get("combos", []), key=lambda c: rank_of(S(c, "resultsJapanese"))):
            ing = '<span class="plus">+</span>'.join(f'<span class="ing">{IcoCls(S(x,"i"))}<a href="#r{i}-{CATK.get(S(x,"n"), "")}" title="이 방의 {CAT_EN.get(S(x,"n"), "")} 식재료 보기">{CAT_EN.get(S(x,"n")) or T(S(x,"j"))}</a></span>' for x in c.get("ingredients", []))
            s += Tr(ing, fx(S(c, "resultsJapanese")))
        s += TEND + "</section>\n"
    # 식재료 색인: 어느 방(숙소 등급) 주방에서 나오는지
    idx = {}
    for i, r in enumerate(data):
        for k, n in CATS:
            for x in r.get(k) or []:
                e = idx.setdefault(S(x, "j"), [n, []])
                if i not in e[1]: e[1].append(i)
    s += '<section class="grp" id="ing-index"><h2>📍 식재료 얻는 곳</h2>'
    s += '<p class="note">식재료는 직접 채집하거나 사는 것이 아니라, 집회소 숙소의 방 등급에 따라 주방 아이루가 준비해 둡니다. 방 등급은 HR이 오르면 바꿀 수 있습니다. 방 이름을 누르면 그 방의 식재료 표로 이동합니다.</p>'
    s += Table("ft meals ingidx", "식재료", "종류", "나오는 방")
    for k, n in CATS:
        for j, (cn, rooms) in idx.items():
            if cn != n: continue
            links = " ".join(f'<a href="#r{i}-{k}">{room_name(data[i])}</a> <span class="meta">({"처음부터" if S(data[i],"rank") in ("","0") else "HR"+H(S(data[i],"rank"))+" 이상"})</span>' for i in rooms)
            s += f'<tr id="{slug(j)}"><td>{TJ(j, where="meal")}</td><td>{n}</td><td>{links}</td></tr>'
    s += TEND + "</section>\n"
    write("meals.html", s + foot())
