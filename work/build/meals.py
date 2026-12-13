"""식사 (MHG: 미나가르데 숙소 방 등급별 주방 아이루)"""
from common import *

CATS = [("meat", "고기"), ("vegetable", "채소"), ("seafood", "해산물"), ("grain", "곡류"), ("oil", "조미료"), ("dairy", "유제품"), ("liquor", "주류")]

CAT_EN = {"Meat": "고기", "Vegetable": "채소", "Seafood": "해산물", "Grain": "곡류", "Oil": "조미료", "Dairy": "유제품", "Liquor": "주류"}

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

def build():
    data = load("meals")
    s = head("meals.html", "식재료 조합", "집회소 숙소의 등급(방 등급)에 따라 주방 아이루가 사용하는 식재료가 달라집니다.<br>식재료는 종류별로 구분되어 있으며, 두 종류를 선택하면 아래 조합표에 따라 식사 효과가 결정됩니다.<br>숙소 이름 옆에 표시된 HR은 해당 숙소를 이용할 수 있는 헌터 랭크를 의미합니다.", True)
    s += '<div class="gtabs seas" data-g="room">'
    for i, r in enumerate(data):
        s += TabBtn("data-t", i, IcoCls(S(r, "icon")) + T(S(r, "japanese")) + (f' <span class="cnt">HR{H(S(r,"rank"))} 이상 부터</span>' if S(r, "rank") not in ("", "0") else ' <span class="cnt">처음부터</span>'))
    s += "</div>\n"
    for i, r in enumerate(data):
        s += f'<section class="grp gpanel{Off(i)}" data-g="room" data-t="{i}"><h2>{IcoCls(S(r,"icon"), " big")}{TJ(S(r,"japanese"))} <span class="meta">' + (f'HR{H(S(r,"rank"))} 이상 부터' if S(r, "rank") not in ("", "0") else "처음부터") + "</span></h2>\n"
        s += "<h3>식재료</h3>" + Table("ft meals", "종류", "식재료")
        for k, n in CATS:
            ings = r.get(k) or []
            s += Tr(f"<b>{n}</b>", '<span class="plus">·</span>'.join(f'<span class="ing">{ILink(S(x,"j"), IcoCls(ITEM_ICON.get(S(x,"j"), "")) + TJ(S(x,"j"), where="meal"))}</span>' for x in ings) or "-")
        s += TEND
        s += "<h3>조합 효과</h3>" + Table("ft meals", "식재료 종류", "효과")
        for c in sorted(r.get("combos", []), key=lambda c: rank_of(S(c, "resultsJapanese"))):
            ing = '<span class="plus">+</span>'.join(f'<span class="ing">{IcoCls(S(x,"i"))}{CAT_EN.get(S(x,"n")) or T(S(x,"j"))}</span>' for x in c.get("ingredients", []))
            s += Tr(ing, fx(S(c, "resultsJapanese")))
        s += TEND + "</section>\n"
    write("meals.html", s + foot())
