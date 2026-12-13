"""방어구(세트별 페이지) + 스킬"""
import re, unicodedata
from common import *

PARTS = ["helm", "torso", "arms", "waist", "legs"]
PART_KO = ["머리", "몸통", "팔", "허리", "다리"]
RES = ["fire", "water", "thunder", "dragon"]   # MHG 내성: 화・수・뇌・용 (빙 없음)
TORSO_UP = {"胴系統倍加": 1}
TORSO_PLUS = {"胴系統＋１": 1, "胴系統＋２": 2}
CLS_NAME, CLS_FILE, CLS_ICON = ["검사", "거너"], ["b", "g"], ["great-sword", "light-bowgun"]

class Piece:
    def __init__(s, part, a):
        s.part = part; s.a = a; s.name = S(a, "japanese"); s.rar = int(a.get("rarity") or 0)
        s.cls = S(a, "class"); s.sex = S(a, "gender")
        s.skills = {S(x, "j") for x in a.get("skills", [])}
        s.mats = {MatJ(x) for x in a.get("mats", [])}
        s.id = f"a{part}-{S(a,'index')}"

# ---------- 세트 묶기 (MH2 ArmorSets.cs 와 같은 방식) ----------
PART_WORDS = sorted(["ヘルム", "キャップ", "ピアス", "フェイク", "【鉢金】", "メイル", "レジスト", "ベスト", "スキン", "シェル", "【胸当て】", "【胴当て】",
    "アーム", "ガード", "カフス", "【篭手】", "フォールド", "コート", "コイル", "ベルト", "【腰当て】", "グリーヴ", "レギンス", "フット", "ブーツ", "【具足】", "【袴】",
    "ヘッド", "マスク", "メット", "ハット", "フード", "スーツ", "ジャケット", "メール", "グラブ", "ガントレット", "アームガード", "ウエスト", "タセット", "ケイル", "パンツ", "ソックス"], key=len, reverse=True)
def norm(s): return unicodedata.normalize("NFKC", s)
def stem(n):
    n = n.replace("キング", "K・")
    for w in PART_WORDS:
        if len(n) > len(w) and n.endswith(w): return n[:-len(w)]
    return None
def hint(n):
    for w in ("ヘルム", "メイル", "アーム", "フォールド", "グリーヴ"):
        if n.endswith(w): return "Blademaster"
    for w in ("キャップ", "レジスト", "ガード", "コート", "レギンス"):
        if n.endswith(w): return "Gunner"
    return ""
def lcp(a, b):
    n = 0
    while n < len(a) and n < len(b) and a[n] == b[n]: n += 1
    return n
def compat(a, b): return a == b or a == "" or b == ""
def jac(a, b):
    u = len(a | b); return 0 if u == 0 else len(a & b) / u

def group_sets(allp):
    n = len(allp); par = list(range(n))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    pairs = []
    for i in range(n):
        a = allp[i]; na = norm(a.name); sa = stem(na)
        for j in range(i + 1, n):
            b = allp[j]
            if a.part == b.part or abs(a.rar - b.rar) > 1 or not compat(a.cls, b.cls) or not compat(a.sex, b.sex): continue
            nb = norm(b.name); l = lcp(na, nb); jc = jac(a.skills, b.skills)
            tail = l >= 1 and "・" in na and "・" in nb and na[na.rfind("・"):] == nb[nb.rfind("・"):]
            ok = (l >= 3 and jc >= 0.34) or (l >= 2 and jc >= 0.99 and len(a.skills) >= 2) or l >= 4 or (tail and jc >= 0.34)
            sb = stem(nb)
            if sa is not None and sa == sb:
                bonus = 50 if (a.cls and b.cls) else 0
                if not a.cls and hint(na) and hint(na) == b.cls: bonus += 1
                if not b.cls and hint(nb) and hint(nb) == a.cls: bonus += 1
                pairs.append((100 + bonus + l + jc * 3, i, j))
            elif ok: pairs.append((l + jc * 3, i, j))
    members = {i: [i] for i in range(n)}
    for _, i, j in sorted(pairs, key=lambda x: -x[0]):
        ra, rb = find(i), find(j)
        if ra == rb: continue
        pa = {allp[x].part for x in members[ra]}
        if any(allp[x].part in pa for x in members[rb]): continue
        both = [allp[x] for x in members[ra] + members[rb]]
        if len({x.cls for x in both if x.cls}) > 1 or len({x.sex for x in both if x.sex}) > 1: continue
        if max(x.rar for x in both) - min(x.rar for x in both) > 1: continue
        par[rb] = ra; members[ra] += members[rb]; del members[rb]
    groups = [[allp[x] for x in m] for m in members.values()]
    cands = []
    for single in [g for g in groups if len(g) == 1]:
        p = single[0]
        if not p.mats: continue
        for g in [g for g in groups if len(g) >= 2]:
            if any(x.part == p.part for x in g) or any(x.rar != p.rar for x in g): continue
            if not all(compat(x.cls, p.cls) and compat(x.sex, p.sex) for x in g): continue
            best = max(jac(x.mats, p.mats) for x in g)
            if best >= 0.5: cands.append((best, id(single), single, g))
    used = set()
    for _, sid, single, g in sorted(cands, key=lambda x: -x[0]):
        if sid in used or any(x.part == single[0].part for x in g): continue
        g.append(single[0]); used.add(sid)
    return [sorted(g, key=lambda x: x.part) for g in groups if not (len(g) == 1 and id(g) in used)]

def set_name(st):
    names = [Tk(p.name) for p in st]
    if len(names) >= 3:
        from collections import Counter
        c = Counter(nm[:2] for nm in names); key, cnt = c.most_common(1)[0]
        if 3 <= cnt < len(names): names = [nm for nm in names if nm[:2] == key]
    pre = names[0]
    for nm in names[1:]: pre = pre[:lcp(pre, nm)]
    pre = pre.rstrip(" ・【[(·")
    if len(st) == 1 or len(pre) < 1: return names[0] + (" 외" if len(st) > 1 else "")
    return pre

def res_spans(res): return " ".join(f'<span class="res {e}' + (" z" if str(res[i]) == "0" else "") + f'">{H(res[i])}</span>' for i, e in enumerate(RES))
def kind(a):
    k = T(S(a, "classJapanese")) if S(a, "classJapanese") else "공용"
    if S(a, "genderJapanese"): k += "・" + T(S(a, "genderJapanese"))
    return k
def skill_pts(skills, sep, bold):
    return sep.join(T(S(x, "j")) + (f" <b>{Sign(S(x,'q'))}</b>" if bold else " " + Sign(S(x, "q"))) for x in skills)

def pt(v):
    try: return int(str(v).replace("+", ""))
    except ValueError: return 0

def set_summary(st, tree):
    d = 0; res = [0, 0, 0, 0]; pts = {}; order = []; tu = 0; tp = 0
    torso = next((p for p in st if p.part == 1), None)
    for p in st:
        d += int(p.a.get("def") or 0)
        for i, r in enumerate(p.a.get("res", [])[:4]): res[i] += int(r)
        for x in p.a.get("skills", []):
            j = S(x, "j")
            if j in TORSO_UP: tu += TORSO_UP[j]; continue
            if j in TORSO_PLUS: tp += TORSO_PLUS[j]; continue
            if j not in pts: pts[j] = 0; order.append(j)
            pts[j] += pt(S(x, "q"))
    if (tu or tp) and torso:
        for x in torso.a.get("skills", []):
            j = S(x, "j")
            if j in TORSO_UP or j in TORSO_PLUS: continue
            if j not in pts: pts[j] = 0; order.append(j)
            pts[j] += pt(S(x, "q")) * tu + tp
    s = f'<div class="setsum"><div class="sumrow"><span class="lbl">세트 합계</span> 방어력 <b>{d}</b>　내성 ' + res_spans(res) + "</div>"
    s += '<div class="sumrow"><span class="lbl">스킬 포인트</span> ' + "　".join(T(j) + f' <b class="{"neg" if pts[j] < 0 else "pos"}">' + ("+" if pts[j] > 0 else "") + f"{pts[j]}</b>" for j in order)
    s += (f' <span class="tag">동계통배가 {tu}부위 반영</span>' if tu else "") + (f' <span class="tag">동계통+{tp} 반영</span>' if tp else "") + "</div>"
    act = []
    for j in order:
        t = tree.get(j)
        if not t: continue
        v = pts[j]; best = None; bp = 0
        for sd in t.get("stages", []):
            sp = pt(sd.get("points"))
            if sp == 0: continue
            if sp > 0 and v >= sp and sp > bp: best, bp = sd, sp
            if sp < 0 and v <= sp and sp < bp: best, bp = sd, sp
        if not best: continue
        eff = EffD(S(best, "d"))
        act.append(f'<li class="{"neg" if bp < 0 else "pos"}"><b>{T(S(best,"j"))}</b> <span class="meta">({T(j)} {"+" if v > 0 else ""}{v})</span>' + (f' <span class="eff">{H(eff)}</span>' if eff else "") + "</li>")
    s += ('<ul class="actsk">' + "".join(act) + "</ul>") if act else '<div class="sumrow note">세트만으로 발동하는 스킬은 없습니다.</div>'
    return s + "</div>"

# 특수 피어스 얻는 법 (게임 텍스트・퀘스트 자료로 확인한 것 + 일본 대사전 위키)
def _q(j):
    import quests
    u = quests.QLINK.get(j)
    return f'<a href="{u}">「{T(j, "quest")}」</a>' if u else f"「{T(j, 'quest')}」"

def _m(j): return ILink(j, TJ(j, "", "armor-mat"))

def howto(j):
    if j in ("剣聖のピアス", "剛弾のピアス"):
        return (f'무구점에서 생산. 소재 중 {_m("老山龍の爪")}는 마을 긴급 퀘스트 {_q("巨大龍の侵攻")}(라오샨룽)에서만 나옵니다. '
                '이 퀘스트는 <b>마을 퀘스트 전부 + 훈련소 퀘스트 전부</b>를 클리어해야 열리므로, 사실상 훈련소 전부 클리어가 조건입니다. '
                f'나머지 소재는 {_m("白銀の角")}(모노블로스 아종), {_m("蒼火竜の翼")}(리오레우스 아종), {_m("桜火竜の棘")}(리오레이아 아종)입니다.')
    if j == "ハヤテのピアス":
        return ('생산할 수 없습니다. <b>모든 비룡을 각각 20마리 이상</b> 토벌한 뒤 코코트 마을 촌장(또는 미나가르데 장로)에게 말을 걸면 '
                '선물로 받습니다. (게임 대사로 확인)')
    if j in ("達人のピアス", "力のピアス", "命のピアス", "技のピアス", "凄腕のピアス"):
        return '훈련소 전용 장비입니다. 훈련소 퀘스트에서 정해진 장비로만 빌려 쓰며, 생산하거나 가질 수 없습니다.'
    if j == "護りのピアス":
        return '특별한 해금 조건 없이 표의 소재로 생산합니다. 초반부터 만들 수 있는 피어스입니다.'
    return ""

def armor_row(p):
    a = p.a
    cells = [Ico(RC(a.get("rarity")), PARTS[p.part]) + "<b>" + TJ(S(a, "japanese"), "", "armor") + "</b>" + (f'<div class="note">{HR(a.get("rankNum"))}</div>' if HR(a.get("rankNum")) else "") + (f'<div class="howto">🔑 {howto(S(a,"japanese"))}</div>' if howto(S(a, "japanese")) else ""),
             kind(a), Rar(S(a, "rarity")), H(S(a, "def")), res_spans(a.get("res", [0, 0, 0, 0])), skill_pts(a.get("skills", []), "<br>", True),
             Mats(a.get("mats"), "armor-mat"), Money(S(a, "forge"))]
    return f'<tr id="{p.id}">' + "".join(f"<td>{c}</td>" for c in cells) + "</tr>\n"

def tabs(cls, cur, rars_by):
    s = '<div class="vtabs parts">'
    for c in range(2):
        r = cur if cur in rars_by[c] else rars_by[c][0]
        s += f'<a class="tab big' + (" on" if c == cls else "") + f'" href="armor-{CLS_FILE[c]}-r{r}.html">{Ico("white", CLS_ICON[c])}{CLS_NAME[c]}</a>'
    s += '<a class="tab home" href="armor.html" title="방어구 목차・전체 검색">↩ 처음으로</a></div>\n<div class="vtabs sub">'
    for r in rars_by[cls]:
        s += f'<a class="tab' + (" on" if r == cur else "") + f'" href="armor-{CLS_FILE[cls]}-r{r}.html">{Ico(RC(r), "torso")}레어 {r}</a>'
    return s + "</div>\n"

LINKC = ({}, {})

def build():
    data = load("armor")
    tree = {S(t, "japanese"): t for t in load("armor_skills")}
    allp = [Piece(i, a) for i, part in enumerate(PARTS) for a in data[part] if a.get("index") and not a.get("dev")]
    sets = group_sets(allp)
    # 검사(b)/거너(g) 페이지: 공용 세트는 양쪽에
    by = {0: {}, 1: {}}
    for st in sets:
        clss = {p.cls for p in st if p.cls}
        r = min(p.rar for p in st)
        for c, cn in enumerate(["Blademaster", "Gunner"]):
            if not clss or cn in clss: by[c].setdefault(r, []).append(st)
    rars_by = {c: sorted(by[c]) for c in by}
    link = {}
    for c in range(2):
        for r in rars_by[c]:
            lst = sorted(by[c][r], key=lambda st: (0 if any(p.cls for p in st) else 1, len(st) == 1, min(p.rar for p in st)))
            s = head(f"armor-{CLS_FILE[c]}-r{r}.html", f"방어구 · {CLS_NAME[c]} · 레어 {r}",
                     "같은 소재 세트로 묶었습니다. 세트마다 모두 착용했을 때의 방어력・내성 합계와 발동 스킬을 적었습니다. MHG 에는 슬롯・장식주가 없습니다.", True)
            s += tabs(c, r, rars_by)
            multi = [st for st in lst if len(st) > 1]; single = [st for st in lst if len(st) == 1]
            s += '<div class="toc">' + "".join(f'<a href="#set-{i+1}">{Ico(RC(st[0].a.get("rarity")), "torso")}{H(set_name(st))}</a>' for i, st in enumerate(multi))
            if single: s += f'<span class="tocsep"></span><a href="#single">단품 {len(single)}개</a>'
            s += "</div>\n"
            hdr = lambda: Cols("ft armor", 860, [20, 8, 4, 5, 15, 16, 24, 8], "이름", "구분", "레어", "방어력", "내성 (화/수/뇌/용)", "스킬", "생산 소재", "가격")
            for i, st in enumerate(multi):
                clsn = {p.cls for p in st if p.cls}
                meta = ("검사" if clsn == {"Blademaster"} else "거너" if clsn == {"Gunner"} else "공용") + f" · {len(st)}부위"
                s += f'<section class="grp card set" id="set-{i+1}"><h2>{Ico(RC(st[0].a.get("rarity")), "torso", " big")}{H(set_name(st))} <span class="meta">{meta}</span></h2>\n'
                s += hdr() + "".join(armor_row(p) for p in st) + TEND
                s += set_summary(st, tree) + "</section>\n"
                for p in st: link.setdefault(p.id, f"armor-{CLS_FILE[c]}-r{r}.html#{p.id}"); LINKC[c].setdefault(p.id, f"armor-{CLS_FILE[c]}-r{r}.html#{p.id}")
            if single:
                s += '<section class="grp card set" id="single"><h2>단품 <span class="meta">세트로 묶이지 않은 부위</span></h2>\n' + hdr()
                s += "".join(armor_row(st[0]) for st in single) + TEND + "</section>\n"
                for st in single: link.setdefault(st[0].id, f"armor-{CLS_FILE[c]}-r{r}.html#{st[0].id}"); LINKC[c].setdefault(st[0].id, f"armor-{CLS_FILE[c]}-r{r}.html#{st[0].id}")
            write(f"armor-{CLS_FILE[c]}-r{r}.html", s + foot())
    # 목차
    s = head("armor.html", "방어구 목록", "검사 / 거너 동일한 소재 세트로 방어구를 묶어 보여 주며,<br>세트 전체를 착용했을 때 발동하는 스킬도 함께 표시합니다.", True)
    s += '<div class="partgrid cls">'
    for c in range(2):
        s += f'<div class="card part"><h2>{Ico("white", CLS_ICON[c], " big")}{CLS_NAME[c]}</h2><div class="vtabs">'
        s += "".join(f'<a class="tab" href="armor-{CLS_FILE[c]}-r{r}.html">{Ico(RC(r), "torso")}레어 {r} <span class="meta">{len([x for x in by[c][r] if len(x) > 1])}세트</span></a>' for r in rars_by[c])
        s += "</div></div>"
    s += '</div>\n'
    sp = [p for p in allp if howto(p.name)]
    s += '<section class="grp card" id="special"><h2>🔑 특수 피어스 얻는 법</h2>' + Table("ft", "이름", "스킬", "얻는 법")
    for p in sp:
        s += f'<tr><td><a href="{link.get(p.id, "#")}">{Ico(RC(p.a.get("rarity")), PARTS[p.part])}{TJ(p.name)}</a></td><td>{skill_pts(p.a.get("skills", []), "<br>", False)}</td><td>{howto(p.name)}</td></tr>\n'
    s += TEND + '<p class="note">출처: 게임 텍스트(촌장 대사・퀘스트 조건), 일본 <a href="https://wikiwiki.jp/nenaiko/%E9%98%B2%E5%85%B7/%E3%83%94%E3%82%A2%E3%82%B9" target="_blank" rel="noopener">몬스터헌터 대사전 위키</a>. '
    s += '빨강・파랑・노랑・검정 피어스(G・S 포함)는 일반 생산 장비라 조건이 없습니다.</p></section>\n'
    s += '<section class="grp idx"><h2>검색 결과</h2>' + Table("ft", "이름", "세트", "부위", "레어", "스킬")
    setof = {}
    for st in sets:
        for p in st: setof[p.id] = set_name(st) if len(st) > 1 else "-"
    for p in allp:
        s += f'<tr><td><a href="{link.get(p.id, "#")}">{Ico(RC(p.a.get("rarity")), PARTS[p.part])}{TJ(p.name)}</a></td><td>{H(setof.get(p.id, "-"))}</td><td>{PART_KO[p.part]}</td><td>{Rar(S(p.a,"rarity"))}</td><td>{skill_pts(p.a.get("skills", []), " ", False)}</td></tr>\n'
    s += TEND + "</section>\n"
    s += "<style>section.idx{display:none}body.searching section.idx{display:block}body.searching #special{display:none}#special td{white-space:normal}#special td:nth-child(2){white-space:nowrap}#special td:last-child{min-width:420px;line-height:1.6}#special .mat-ja,#special td:last-child .ja{display:none}</style>\n"
    write("armor.html", s + foot())
    return link, allp, sets

# ---------------- 스킬 ----------------
SK_CAT = {
    0: ["attack", "sharpness", "handicraft", "swordsmanship", "sense", "normal-up", "pierce-up", "pellet-up", "normal-add", "pierce-add", "pellet-add", "crag-add", "clust-add", "reload", "recoil", "rapid-fire", "poison", "paralysis", "sleep", "stun", "status", "bomber", "throw"],
    1: ["defense", "health", "guard", "guard-up", "auto-guard", "earplugs", "wind-pressure", "protection", "fire-res", "water-res", "thunder-res", "dragon-res", "element-res", "heat-res", "cold-res", "recovery-speed", "recovery-items", "anti-theft", "fate", "torso-up", "torso-plus"],
}
def sk_cat(i):
    for c, ids in SK_CAT.items():
        if i in ids: return c
    return 2
SK_TAB = [("공격계", "red"), ("방어계", "blue"), ("유틸계", "green")]

def skills(armor_link, allp):
    data = load("armor_skills")
    holders = {}
    for p in allp:
        for x in p.a.get("skills", []): holders.setdefault(S(x, "j"), []).append((pt(S(x, "q")), p))
    s = head("armor-skills.html", "스킬 목록", "방어구의 스킬 포인트 합계가 +10 이상 또는 -10 이하가 되면 해당 스킬이 발동합니다.<br>스킬을 클릭하면 단계별 발동 효과와 해당 스킬의 포인트가 높은 방어구를 확인할 수 있습니다.")
    s += SearchBox("스킬 찾기 (예: 귀마개, 공격)")
    cats = {0: [], 1: [], 2: []}
    for i, t in enumerate(data): cats[sk_cat(S(t, "id"))].append((i, t))
    s += '<div class="vtabs wtabs">' + "".join(TabBtn("data-c", c, Ico(col, "gem") + f'{n} <span class="cnt">{len(cats[c])}</span>') for c, (n, col) in enumerate(SK_TAB)) + "</div>\n"
    wd = {}
    for c, (n, col) in enumerate(SK_TAB):
        s += f'<section class="wcls{Off(c)}" data-c="{c}"><h2>{Ico(col, "gem", " big")}{n}</h2><div class="skgrid">'
        for i, t in sorted(cats[c], key=lambda x: Tk(S(x[1], "japanese"))):
            st = [x for x in t.get("stages", []) if pt(x.get("points")) > 0]
            rng = T(S(st[0], "j")) + (" ~ " + T(S(st[-1], "j")) if len(st) > 1 else "") if st else ""
            s += f'<button type="button" class="wn sk" data-w="{i}">{Ico(col, "gem")}<span class="sk-t"><span class="nm">{T(S(t,"japanese"),"skill")}</span><span class="ja sk-ja">{H(S(t,"japanese"))}</span><span class="sk-r">{rng}</span></span></button>'
            # 상세
            d = f'<div class="wd-head">{Ico(col, "gem", " big")}<div><b class="wd-name">{T(S(t,"japanese"))}</b><div class="wd-ja">{H(S(t,"japanese"))}</div><div class="meta">{n}</div></div></div>'
            d += '<table class="sk-st wd-stats"><tr><th>포인트</th><th>발동 스킬</th><th>효과</th></tr>' + "".join(
                f'<tr class="{"neg" if pt(x.get("points")) < 0 else "pos"}"><td class="num">{H(S(x,"points"))}</td><td><b>{T(S(x,"j"),"skill-stage")}</b></td><td>{H(EffD(S(x,"d")))}</td></tr>' for x in t.get("stages", [])) + "</table>"
            if S(t, "desc"): d += f'<p class="sk-desc">{P(S(t,"desc"))}</p>'
            hs = sorted(holders.get(S(t, "japanese"), []), key=lambda x: -x[0])
            pos = [h for h in hs if h[0] > 0][:30]
            if pos:
                d += '<h4 class="wd-h">포인트가 높은 방어구</h4><div class="wd-mats">' + " ".join(
                    f'<a class="xlink mat" href="{armor_link.get(p.id, "armor.html")}">{Ico(RC(p.a.get("rarity")), PARTS[p.part])}{T(p.name)} <b>{Sign(q)}</b></a>' for q, p in pos) + "</div>"
            wd[i] = d
        s += "</div></section>\n"
    s += Popup() + "<script>window.WD={" + ",".join(f"{k}:{Js(v)}" for k, v in wd.items()) + "};</script>\n"
    write("armor-skills.html", s + foot())
