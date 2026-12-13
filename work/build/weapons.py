"""무기: 강화 트리(weapons.html) + 표(weapons-table.html)"""
import json, os
from common import *

CLASSES = [  # (json 키, 위키 표 id, 일본어, 아이콘)
    ("greatswords", "greatswords", "大剣", "great-sword"),
    ("swords", "swords", "片手剣", "sword"),
    ("dualSwords", "dual-swords", "双剣", "dual-swords"),
    ("hammers", "hammers", "ハンマー", "hammer"),
    ("lances", "lances", "ランス", "lance"),
    ("lbg", "lbg", "ライトボウガン", "light-bowgun"),
    ("hbg", "hbg", "ヘビィボウガン", "heavy-bowgun"),
]
GUN = {"lbg", "hbg"}

AMMO = [("normal", "通常弾"), ("pierce", "貫通弾"), ("pellet", "散弾"), ("crag", "徹甲榴弾"), ("clust", "拡散弾"),
        ("recover", "回復弾"), ("poison", "毒弾"), ("stun", "麻痺弾"), ("sleep", "睡眠弾"),
        ("flame", "火炎弾"), ("water", "水冷弾"), ("thunder", "電撃弾"), ("dragon", "滅龍弾"),
        ("tranq", "捕獲用麻酔弾"), ("paint", "ペイント弾"), ("demon", "鬼人弾"), ("armor", "硬化弾")]

def cls_ko(key):
    for k, _, ja, _ in CLASSES:
        if k == key: return Tk(ja)
    return key
def cls_icon(key):
    for k, _, _, ic in CLASSES:
        if k == key: return ic
    return "mystery"

def ammo_cell(w, sep=" "):
    parts = []
    for k, ja in AMMO:
        v = w.get(k)
        if v in (None, ""): continue
        arr = v if isinstance(v, list) else [v]
        lv = []; any_ = False
        for x in arr:
            if x in ("", None): lv.append("·")
            elif int(x) < 0: lv.append(f'<em title="스킬로 장전 가능">+{-int(x)}</em>'); any_ = True
            else: lv.append(H(x)); any_ = True
        if any_: parts.append(f'<span class="ammo"><b>{T(ja)}</b> ' + "/".join(lv) + "</span>")
    return sep.join(parts)

def reload_recoil(w):
    return (T(S(w, "reloadJapanese")) if S(w, "reloadJapanese") else "-") + " / " + (T(S(w, "recoilJapanese")) if S(w, "recoilJapanese") else "-")

def forge_mats(w): return w.get("forge") or w.get("mats") or []

def acquire_note(w):
    n = []
    if HR(w.get("rankNum")): n.append(HR(w.get("rankNum")))
    if w.get("gOnly") or w.get("mhg"): n.append("G 신규")
    return n

# ---------------- 트리 ----------------
class Node:
    __slots__ = ("id", "level", "group", "pre", "w", "key", "parent", "kids", "row", "col", "main", "link")
    def __init__(s): s.parent = None; s.kids = []; s.main = False; s.link = None; s.w = None

def build_tree():
    codes = json.load(open(os.path.join(INPUT, "weapon_tree.json"), encoding="utf-8"))
    data = load("weapons")
    by_idx = {}
    for key, *_ in CLASSES:
        for w in data[key]:
            by_idx.setdefault(key, {})[int(w["index"])] = w
    # 위키 표 id → json 키
    wiki2key = {wid: k for k, wid, *_ in CLASSES}
    all_, groups = [], {}
    gid = -1
    for wid, line in codes.items():
        key = wiki2key[wid]
        for tok in line.split():
            if tok.startswith("#"):
                gid += 1; name = tok[1:]
                if name: groups[name] = gid
                continue
            ref, c = tok.rsplit(":", 1)
            n = Node(); n.level = int(c[:-1]); n.pre = c[-1]; n.group = gid; n.key = key
            if ref.startswith("@"): n.link = ref[1:]
            else: n.w = by_idx[key].get(int(ref))
            n.id = len(all_); all_.append(n)
    # 부모: 위키 들여쓰기 + ∟ (MH2 WeaponTree.cs 와 같은 규칙)
    bygrp = {}
    for n in all_: bygrp.setdefault(n.group, []).append(n)
    for g, lst in bygrp.items():
        for i, n in enumerate(lst):
            if n.pre == "-": continue
            for j in range(i - 1, -1, -1):
                p = lst[j]
                if p.level > n.level: continue
                if p.level < n.level: n.parent = p
                else: n.parent = p.parent if p.pre == "L" else p
                break
    # 다른 무기 종류로 이어지는 링크(한손검 → 쌍검): 링크 대상 묶음의 첫 무기가 링크의 부모를 이어받는다
    first_of = {}
    for n in all_:
        if n.group not in first_of: first_of[n.group] = n
    for n in all_:
        if n.link and n.link in groups:
            f = first_of[groups[n.link]]
            if f.pre != "-" and f.parent is None: f.parent = n.parent; f.pre = "L"
    ok = lambda x: x.w is not None and not x.w.get("dev")
    for n in all_:
        p = n.parent
        while p is not None and not ok(p): p = p.parent
        n.parent = p
    res = [n for n in all_ if ok(n)]
    for n in res:
        if n.parent: n.parent.kids.append(n)
    for n in res:
        n.main = n.parent is not None and n.parent.level == n.level and n.pre != "-" and n.parent.key == n.key
    # 위키 트리 표에 없는 무기(보우건 등)도 노드로
    seen = {(n.key, int(n.w["index"])) for n in res}
    for key, *_ in CLASSES:
        for w in data[key]:
            if (key, int(w["index"])) in seen or w.get("dev"): continue
            n = Node(); n.level = 0; n.pre = "-"; n.group = 10000 + len(res); n.key = key; n.w = w; n.id = len(all_) + len(res)
            res.append(n)
    return res

CW, RH, LW, NW, NH = 100, 64, 100, 92, 56

def place(n, row, col, keep, placed, st, labels):
    n.row, n.col = row, col; placed.append(n)
    kids = [k for k in n.kids if k in keep]
    main = next((k for k in kids if k.main), None)
    if main: place(main, row, col + 1, keep, placed, st, labels)
    for k in kids:
        if k is main: continue
        st[0] += 1; labels[st[0]] = T(S(k.w, "japanese")) + " 파생"
        place(k, st[0], col + 1, keep, placed, st, labels)

def render(nodes, key, node_html):
    keep = set()
    for n in nodes:
        if n.key == key:
            p = n
            while p is not None and p not in keep: keep.add(p); p = p.parent
    roots = [n for n in nodes if n in keep and n.parent is None]
    if all(not [k for k in r.kids if k in keep] for r in roots):
        out = '<p class="wflat-note">이 무기는 강화 없이 공방에서 바로 생산합니다. 아이콘을 누르면 성능과 생산 소재가 나옵니다.</p><div class="wflat">'
        for r in sorted(roots, key=lambda r: (int(r.w.get("rarity") or 0), int(r.w["index"]))):
            out += f'<button type="button" class="wn flat" data-w="{r.id}">{node_html(r)}</button>'
        return out + "</div>"
    out = ""
    grp_order = []
    for r in roots:
        if r.group not in grp_order: grp_order.append(r.group)
    for g in grp_order:
        st = [0]; placed = []; labels = {}
        first = True
        for r in [r for r in roots if r.group == g]:
            if not first: st[0] += 1
            first = False
            labels[st[0]] = T(S(r.w, "japanese")) + " 계열"
            place(r, st[0], 0, keep, placed, st, labels)
        rows = st[0] + 1; cols = max(n.col for n in placed) + 1
        w, h = LW + cols * CW, rows * RH
        out += f'<div class="wtree" style="width:{w}px;height:{h}px">'
        for i in range(rows):
            out += f'<div class="wrow' + (" alt" if i % 2 else "") + f'" style="top:{i*RH}px;width:{w}px"><span class="wlab">{labels.get(i, "")}</span></div>'
        svg = f'<svg class="wlines" width="{w}" height="{h}">'
        f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
        for n in placed:
            for k in n.kids:
                if k not in placed: continue
                x1, y1 = LW + n.col * CW + NW, n.row * RH + RH / 2
                x2, y2 = LW + k.col * CW, k.row * RH + RH / 2
                xm = x1 + (x2 - x1) / 2
                d = f"M{f(x1)} {f(y1)} H{f(x2-4)}" if y1 == y2 else f"M{f(x1)} {f(y1)} H{f(xm)} V{f(y2)} H{f(x2-4)}"
                svg += f'<path d="{d}"/><path class="ah" d="M{f(x2-8)} {f(y2-4)} L{f(x2-2)} {f(y2)} L{f(x2-8)} {f(y2+4)}Z"/>'
        out += svg + "</svg>"
        for n in placed:
            other = n.key != key
            out += f'<button type="button" class="wn' + (" other" if other else "") + f'" data-w="{n.id}" style="left:{LW+n.col*CW}px;top:{n.row*RH+(RH-NH)//2}px">{node_html(n)}</button>'
        out += "</div>\n"
    return out

def detail(n):
    w = n.w; key = n.key; gun = key in GUN
    s = (f'<div class="wd-head">{Ico(RC(w.get("rarity")), cls_icon(key), " big")}<div><b class="wd-name">{T(S(w,"japanese"),"weapon")}</b>'
         f'<div class="wd-ja">{H(S(w,"japanese"))}</div><div class="meta">{H(cls_ko(key))} · 레어 {H(S(w,"rarity"))}</div></div></div>')
    rows = [("공격력", f'<b>{Num(S(w,"attack"))}</b>')]
    if not gun: rows.append(("속성", AttrChip(S(w, "attribute"), S(w, "attributeValue"))))
    if S(w, "defense"): rows.append(("방어", "+" + H(S(w, "defense"))))
    if gun:
        rows.append(("장전 / 반동", reload_recoil(w)))
        rows.append(("장전 가능 탄", ammo_cell(w, "<br>")))
    else:
        sh = w.get("sharpnessLevels")
        if sh: rows.append(("예리도", SharpBar(sh.get("normal"), "n wide") + '<div class="meta">장인 적용</div>' + SharpBar(sh.get("handicraft"), "n wide")))
    rows.append(("가격", Money(S(w, "price")) + (f' <span class="meta">(구입 {Money(S(w,"buy"))})</span>' if S(w, "buy") else "")))
    note = acquire_note(w)
    if note: rows.append(("조건", " · ".join(note)))
    s += '<table class="wd-stats">' + "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in rows) + "</table>"
    fm = Mats(forge_mats(w), "weapon-mat")
    s += '<h4 class="wd-h"><span class="mk">생산</span> 바로 만들기</h4><div class="wd-mats">' + (fm or '<span class="meta">바로 만들 수 없음 (강화로만 입수)</span>') + "</div>"
    if n.parent is not None:
        p = n.parent
        s += (f'<h4 class="wd-h"><span class="mk up">강화</span> <button type="button" class="wd-link" data-w="{p.id}">{Ico(RC(p.w.get("rarity")), cls_icon(p.key))}{T(S(p.w,"japanese"))}</button> 에서</h4>'
              f'<div class="wd-mats">' + (Mats(w.get("upgrade"), "weapon-mat") or "-") + "</div>")
    elif w.get("upgrade"):
        s += '<h4 class="wd-h"><span class="mk up">강화</span> 소재</h4><div class="wd-mats">' + Mats(w.get("upgrade"), "weapon-mat") + "</div>"
    if n.kids:
        s += '<h4 class="wd-h">다음 강화</h4><div class="wd-next">' + "".join(
            f'<button type="button" class="wd-link" data-w="{k.id}">{Ico(RC(k.w.get("rarity")), cls_icon(k.key))}{T(S(k.w,"japanese"))}</button>' for k in n.kids) + "</div>"
    elif not gun:
        s += '<div class="wd-final">★ 최종 강화</div>'
    return s

def weapons_tree(nodes):
    s = head("weapons.html", "무기 강화 트리", "생산(최초 제작)부터 최종 강화까지 화살표로 연결되어 있습니다. 가로로 이어지는 경로는 본 계보, 아래로 갈라지는 경로는 「파생」입니다. 아이콘을 클릭하면 무기의 성능과 생산・강화에 필요한 소재를 확인할 수 있습니다. 아이콘 색상은 레어도를 나타냅니다."
             ' <a href="weapons-table.html">표로 보기</a>')
    s += SearchBox("무기 이름 찾기")
    s += '<div class="vtabs wtabs">' + "".join(TabBtn("data-c", i, Ico("white", ic) + H(Tk(ja))) for i, (k, _, ja, ic) in enumerate(CLASSES)) + "</div>\n"
    nh = lambda n: Ico(RC(n.w.get("rarity")), cls_icon(n.key)) + f'<span class="nm">{NB(Tk(S(n.w,"japanese"),"weapon"))}</span>'
    for i, (k, _, ja, ic) in enumerate(CLASSES):
        s += f'<section class="wcls{Off(i)}" data-c="{i}"><h2>{Ico("white", ic, " big")}{H(Tk(ja))}</h2><div class="wscroll">'
        s += render(nodes, k, nh) + "</div></section>\n"
    s += Popup()
    ci = {k: i for i, (k, *_) in enumerate(CLASSES)}
    s += "<script>window.WD={" + ",".join(f"{n.id}:{Js(detail(n))}" for n in nodes) + "};window.WC={" + ",".join(f"{n.id}:{ci[n.key]}" for n in nodes) + "};</script>\n"
    write("weapons.html", s + foot())

def weapons_table(nodes):
    data = load("weapons")
    s = head("weapons-table.html", "무기 (표)", '무기 종류별 성능과 생산・강화 소재를 표로 봅니다. <a href="weapons.html">강화 트리로 보기</a>. 예리도 막대: 위는 기본, 아래 얇은 줄은 스킬 「장인」 적용 시.', True)
    s += '<div class="toc">' + "".join(f'<a href="#{Slug(k)}">{Ico("white", ic)}{H(Tk(ja))}</a>' for k, _, ja, ic in CLASSES) + "</div>\n"
    for k, _, ja, ic in CLASSES:
        gun = k in GUN
        s += f'<section class="grp" id="{Slug(k)}"><h2>{Ico("white", ic, " big")}{H(Tk(ja))}</h2>\n'
        if gun: s += Cols("ft wpn gun", 900, [17, 5, 6, 12, 36, 8, 16], "이름", "레어", "공격력", "장전 / 반동", "장전 가능 탄 (LV1/2/3)", "가격", "생산 소재")
        else: s += Cols("ft wpn", 900, [17, 5, 6, 8, 5, 14, 8, 37], "이름", "레어", "공격력", "속성", "방어", "예리도", "가격", "생산・강화 소재")
        for w in data[k]:
            if w.get("dev"): continue
            name = Ico(RC(w.get("rarity")), ic) + "<b>" + TJ(S(w, "japanese"), "", "weapon") + "</b>"
            note = acquire_note(w)
            if note: name += '<div class="note">' + " · ".join(note) + "</div>"
            fm = Mats(forge_mats(w), "weapon-mat"); up = Mats(w.get("upgrade"), "weapon-mat")
            mats = (f'<div class="mrow"><span class="mk">생산</span>{fm}</div>' if fm else "") + (f'<div class="mrow"><span class="mk up">강화</span>{up}</div>' if up else "")
            atk = f'<b>{Num(S(w,"attack"))}</b>'
            if gun:
                s += Tr(name, Rar(S(w, "rarity")), atk, reload_recoil(w), ammo_cell(w), Money(S(w, "price")), mats, attrs=f' id="w-{k}-{S(w,"index")}"')
            else:
                sh = w.get("sharpnessLevels") or {}
                bar = SharpBar(sh.get("normal"), "n") + SharpBar(sh.get("handicraft"), "h")
                s += Tr(name, Rar(S(w, "rarity")), atk, AttrChip(S(w, "attribute"), S(w, "attributeValue")), ("+" + H(S(w, "defense"))) if S(w, "defense") else "-", bar, Money(S(w, "price")), mats, attrs=f' id="w-{k}-{S(w,"index")}"')
        s += TEND + "</section>\n"
    write("weapons-table.html", s + foot())

def build():
    nodes = build_tree()
    weapons_tree(nodes); weapons_table(nodes)
    return nodes
