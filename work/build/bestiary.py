"""몬스터 페이지 (MH2 DB Bestiary 를 MHG 자료 구조에 맞춰 옮김)"""
import os, re
from common import *

GLINK = {}  # (퀘스트 일본어 이름, 목표 일본어) → 퀘스트 링크 (quests.init_links 가 채움)
RARE_Q = [("リオレウス討伐指令", "リオレウスの討伐"), ("蒼き火竜の咆哮", "蒼リオレウスの討伐"), ("森と丘の銀竜", "銀リオレウスの討伐"),
          ("ジャングルの女王", "リオレイアの討伐"), ("桜舞う密林", "桜リオレイアの討伐"), ("幻の金竜を探して", "金リオレイアの討伐"),
          ("天と地の怒り", "リオレイアとリオレウスの討伐"), ("右手に火輪、左手に月輪", "金リオレイアと銀リオレウスの討伐")]

def _ql(j, g):
    name = f"「{T(j, 'quest')}」"
    return f'<a href="{GLINK[(j, g)]}">{name}</a>' if (j, g) in GLINK else name

def rare_unlock(mid=None):
    """리오레우스/리오레이아 희소종 퀘스트 받는 방법 (Wii판, main.dol 0x8028E120 출현 판정과 세이브 크기 기록으로 확인)"""
    Q = {k[0]: _ql(*k) for k in RARE_Q}
    rows = []
    if mid in (None, "silver-rathalos"):
        rows.append(f'<li><b>리오레우스 희소종</b> {Q["森と丘の銀竜"]}: G급 {Q["リオレウス討伐指令"]} → {Q["蒼き火竜の咆哮"]} 클리어 + 공통 금관 조건</li>')
    if mid in (None, "gold-rathian"):
        rows.append(f'<li><b>리오레이아 희소종</b> {Q["幻の金竜を探して"]}: G급 {Q["ジャングルの女王"]} → {Q["桜舞う密林"]} 클리어 + 공통 금관 조건</li>')
    if mid is None:
        rows.append(f'<li><b>희소종 2마리</b> {Q["右手に火輪、左手に月輪"]}: G급 {Q["天と地の怒り"]} 클리어 + 공통 금관 조건</li>')
    return ('<div class="unlock"><b>🔓 퀘스트 받는 방법</b> <span class="meta">(Wii판)</span><ul>'
            + '<li>온라인 집회소(거리) 퀘스트 G급 ★8 (HR27~30)에만 나오며, 마을 오프라인 퀘스트에는 나오지 않습니다.</li>'
            + "".join(rows)
            + '<li><b>공통 금관 조건</b>: 아래 11종의 토벌 기록 <b>최대 크기</b>가 모두 금관 크기 이상이어야 합니다. 아종(・희소종) 기록도 인정되며, 같은 종류 중 가장 큰 기록으로 판정합니다. 모노블로스는 마을 퀘스트에만 나옵니다. 키린・라오샨룽・미라보레아스・도스람포스・도스게네포스・도스이오스는 검사하지 않습니다.<table class="st"><tr><th>몬스터</th><th>필요 크기</th><th>금관 크기</th></tr><tr><td><a href="bestiary.html#w-yian-kut-ku">얀쿡크</a></td><td class="num">122%</td><td class="num">1,122.2 cm</td></tr><tr><td><a href="bestiary.html#w-gypceros">게리오스</a></td><td class="num">125%</td><td class="num">1,267.1 cm</td></tr><tr><td><a href="bestiary.html#w-cephadrome">도스가레오스</a></td><td class="num">122%</td><td class="num">1,876.7 cm</td></tr><tr><td><a href="bestiary.html#w-rathian">리오레이아</a></td><td class="num">129%</td><td class="num">2,122.8 cm</td></tr><tr><td><a href="bestiary.html#w-khezu">푸루푸루</a></td><td class="num">135%</td><td class="num">1,178.8 cm</td></tr><tr><td><a href="bestiary.html#w-rathalos">리오레우스</a></td><td class="num">127%</td><td class="num">2,069.3 cm</td></tr><tr><td><a href="bestiary.html#w-plesioth">가노토토스</a></td><td class="num">134%</td><td class="num">3,102.4 cm</td></tr><tr><td><a href="bestiary.html#w-diablos">디아블로스</a></td><td class="num">139%</td><td class="num">2,770.8 cm</td></tr><tr><td><a href="bestiary.html#w-gravios">그라비모스</a></td><td class="num">135%</td><td class="num">2,834.9 cm</td></tr><tr><td><a href="bestiary.html#w-basarios">바살모스</a></td><td class="num">129%</td><td class="num">1,673.9 cm</td></tr><tr><td><a href="bestiary.html#w-monoblos">모노블로스</a></td><td class="num">127%</td><td class="num">2,545.3 cm</td></tr></table></li>'
            + '<li class="meta">근거: 게임 프로그램의 퀘스트 출현 판정(main.dol 0x8028E120)과 세이브의 크기 기록으로 확인 (기준 %는 기본 크기 대비 배율, cm는 토벌 기록 화면 표시값).</li>'
            + '</ul></div>\n')

SPEC = {
    "조룡종": ["velociprey", "giaprey", "velocidrome", "genprey", "gendrome", "ioprey", "iodrome", "yian-kut-ku", "blue-yian-kut-ku", "gypceros", "purple-gypceros"],
    "비룡종": ["rathian", "pink-rathian", "gold-rathian", "rathalos", "azure-rathalos", "silver-rathalos", "khezu", "red-khezu", "basarios", "gravios", "black-gravios", "monoblos", "white-monoblos", "diablos", "black-diablos"],
    "어룡종": ["cephalos", "cephadrome", "plesioth", "green-plesioth"],
    "고룡종": ["kirin", "lao-shan-lung", "ashen-lao-shan-lung", "fatalis", "crimson-fatalis"],
    "아수종・갑충종": ["bullfango", "vespoid", "hornetaur"],
    "초식종・수인종": ["kelbi", "mosswine", "aptonoth", "apceros", "felyne", "melynx"],
}
HZ_HEAD = ["베기", "타격", "탄", "화", "수", "뇌", "용"]
ST_NAME = {"poison": "독", "paralysis": "마비", "sleep": "수면", "stun": "기절"}
RANK_KO = {"Village": "마을", "Low Rank": "하위", "High Rank": "상위", "G Rank": "G급", "Event": "이벤트"}

# 영어 이름 → 일본어 (퀘스트・보수 분류에서 씀)
def en_map():
    return {S(m, "name"): S(m, "japanese") for m in load("monsters")}

def star_row(v, names):
    s = ""
    for i, n in enumerate(names):
        if i >= len(v): break
        k = int(v[i]); s += f'<span class="star">{n} <b>{"★"*k}<i>{"☆"*max(0, 3-k)}</i></b></span>'
    return s + "<br>"

def hitzones(hz):
    s = Table("st hz", "부위", *HZ_HEAD)
    for h in hz:
        z = [str(x) for x in h.get("zones", [])]
        cells = [TJ(S(h, "japanese"), where="hitzone")]
        for i in range(7):
            v = z[i] if i < len(z) else ""
            try: n = int(v)
            except ValueError: n = 0
            cells.append(f'<b class="hi">{H(v)}</b>' if (i < 3 and n >= 45) or (i >= 3 and n >= 25) else H(v))
        s += Tr(*cells)
    return s + TEND

def reward_table(head, mats):
    s = '<table class="rw">' + (f"<caption>{head}</caption>" if head else "")
    for d in mats:
        j = MatJ(d)
        s += f'<tr><td>{ILink(j, IcoCls(ITEM_ICON.get(j, "")) + TJ(j, where="carve"))}</td><td class="num">{H(S(d, "p") or S(d, "percent"))}%</td></tr>'
    return s + "</table>"

# 고룡 체력: 원본 자료에 기본 체력이 비었거나(라오샨룽) 틀려서(미라보레아스 32000, 홍룡 ??) PS2판 MHG 게임 값으로 채움
# (PS2 메모리의 몬스터별 기본 체력표 × 레벨 배율표)
ELDER_HP = {"lao-shan-lung": {"baseHP": 26666, "stats": [{"l": 1, "h": 7999, "a": "1", "d": "1"}, {"l": 2, "h": 10666, "a": "1", "d": "1"}, {"l": 3, "h": 13333, "a": "1.01", "d": "1"}, {"l": 4, "h": 15999, "a": "1.03", "d": "1"}, {"l": 5, "h": 18666, "a": "1.05", "d": "1"}, {"l": 6, "h": 26666, "a": "1.2", "d": "0.95"}, {"l": 7, "h": 26666, "a": "1.2", "d": "0.95"}, {"l": 8, "h": 26666, "a": "1.5", "d": "0.9"}, {"l": 9, "h": 26666, "a": "2.2", "d": "0.75"}, {"l": 10, "h": 31999, "a": "2.8", "d": "0.65"}, {"l": 11, "h": 26666, "a": "2.8", "d": "0.7"}, {"l": 12, "h": 26666, "a": "2.8", "d": "0.7"}, {"l": 13, "h": 26666, "a": "2.8", "d": "0.7"}, {"l": 14, "h": 26666, "a": "2.8", "d": "0.7"}, {"l": 15, "h": 26666, "a": "2.8", "d": "0.7"}, {"l": 16, "h": 26666, "a": "2.8", "d": "0.7"}]}, "ashen-lao-shan-lung": {"baseHP": 26666, "stats": [{"l": 1, "h": 7999, "a": "1", "d": "1"}, {"l": 2, "h": 10666, "a": "1", "d": "1"}, {"l": 3, "h": 13333, "a": "1.01", "d": "1"}, {"l": 4, "h": 15999, "a": "1.03", "d": "1"}, {"l": 5, "h": 18666, "a": "1.05", "d": "1"}, {"l": 6, "h": 26666, "a": "1.2", "d": "0.95"}, {"l": 7, "h": 26666, "a": "1.2", "d": "0.95"}, {"l": 8, "h": 26666, "a": "1.5", "d": "0.9"}, {"l": 9, "h": 26666, "a": "2.2", "d": "0.75"}, {"l": 10, "h": 31999, "a": "2.8", "d": "0.65"}, {"l": 11, "h": 26666, "a": "2.8", "d": "0.7"}, {"l": 12, "h": 26666, "a": "2.8", "d": "0.7"}, {"l": 13, "h": 26666, "a": "2.8", "d": "0.7"}, {"l": 14, "h": 26666, "a": "2.8", "d": "0.7"}, {"l": 15, "h": 26666, "a": "2.8", "d": "0.7"}, {"l": 16, "h": 26666, "a": "2.8", "d": "0.7"}]}, "fatalis": {"baseHP": 26666, "stats": [{"l": 1, "h": 26666, "a": "1", "d": "1"}, {"l": 2, "h": 26666, "a": "1.2", "d": "0.95"}, {"l": 3, "h": 26666, "a": "1.8", "d": "0.75"}, {"l": 4, "h": 18666, "a": "2", "d": "0.75"}, {"l": 5, "h": 19999, "a": "2", "d": "0.75"}, {"l": 6, "h": 21332, "a": "2", "d": "0.75"}, {"l": 7, "h": 26666, "a": "1.8", "d": "0.75"}, {"l": 8, "h": 26666, "a": "2", "d": "0.75"}, {"l": 9, "h": 26666, "a": "2.2", "d": "0.75"}, {"l": 10, "h": 26666, "a": "2", "d": "0.75"}, {"l": 11, "h": 17332, "a": "2.7", "d": "0.85"}, {"l": 12, "h": 11999, "a": "2.5", "d": "0.85"}, {"l": 13, "h": 11999, "a": "2.6", "d": "0.85"}, {"l": 14, "h": 13333, "a": "2.6", "d": "0.85"}, {"l": 15, "h": 14666, "a": "2.6", "d": "0.85"}, {"l": 16, "h": 15999, "a": "2.65", "d": "0.85"}]}, "crimson-fatalis": {"baseHP": 20000, "stats": [{"l": 1, "h": 20000, "a": "1", "d": "1"}, {"l": 2, "h": 20000, "a": "1.2", "d": "0.95"}, {"l": 3, "h": 20000, "a": "1.8", "d": "0.75"}, {"l": 4, "h": 13999, "a": "2", "d": "0.75"}, {"l": 5, "h": 15000, "a": "2", "d": "0.75"}, {"l": 6, "h": 16000, "a": "2", "d": "0.75"}, {"l": 7, "h": 20000, "a": "1.8", "d": "0.75"}, {"l": 8, "h": 20000, "a": "2", "d": "0.75"}, {"l": 9, "h": 20000, "a": "2.2", "d": "0.75"}, {"l": 10, "h": 20000, "a": "2", "d": "0.75"}, {"l": 11, "h": 12999, "a": "2.7", "d": "0.85"}, {"l": 12, "h": 8999, "a": "2.5", "d": "0.85"}, {"l": 13, "h": 8999, "a": "2.6", "d": "0.85"}, {"l": 14, "h": 10000, "a": "2.6", "d": "0.85"}, {"l": 15, "h": 11000, "a": "2.6", "d": "0.85"}, {"l": 16, "h": 12000, "a": "2.65", "d": "0.85"}]}}

def build():
    data = load("monsters")
    for m in data:
        if S(m, "id") in ELDER_HP: m.update(ELDER_HP[S(m, "id")])
    spec_of = {mid: i for i, ids in enumerate(SPEC.values()) for mid in ids}
    names = list(SPEC)
    tiles = [[] for _ in range(len(names) + 1)]
    pops = []
    for m in data:
        mid = S(m, "id"); sp = spec_of.get(mid, len(names))
        img = f"images/monsters/{S(m,'image')}.jpg"
        if not os.path.exists(os.path.join(OUT, img)): img = ""
        size = "소형" if S(m, "category") == "0" else "대형"
        g = ' <span class="tag">G</span>' if m.get("gOnly") else ""
        tiles[sp].append(f'<button type="button" class="wn mon" data-w="{H(mid)}">' + (f'<img src="{img}" alt="" loading="lazy">' if img else '<span class="noimg"></span>')
                         + f'<span class="nm">{T(S(m,"japanese"),"monster")}</span><span class="mt">{size}{" · G급 추가" if m.get("gOnly") else ""}</span></button>')
        b = '<div class="mon-head">' + (f'<img src="{img}" alt="">' if img else "") + f'<div><b class="wd-name">{T(S(m,"japanese"))}{g}</b><div class="wd-ja">{H(S(m,"japanese"))}</div>'
        b += f'<div class="meta">{names[sp] + " · " if sp < len(names) else ""}{size} · 기본 체력 {H(S(m,"baseHP"))}</div></div></div>\n'
        desc = S(m, "descriptionJapanese")
        if desc:
            src = re.search(r"<sub>\[(.*?)\]</sub>", desc)
            body = re.sub(r"\s*<sub>.*?</sub>", "", desc)
            b += f'<p class="eco">{T(body, "eco")}' + (f' <span class="src">(출처: {H(src.group(1))})</span>' if src else "") + "</p>\n"
        if mid in ("silver-rathalos", "gold-rathian"): b += rare_unlock(mid)
        if m.get("notes"): b += '<ul class="notes">' + "".join(f"<li>{P(x)}</li>" for x in m["notes"]) + "</ul>\n"
        if m.get("healing"): b += '<p class="note"><b>회복:</b> ' + " ".join(P(x) for x in m["healing"]) + "</p>\n"
        if S(m, "hpSpecial"): b += f'<p class="note">{P(S(m,"hpSpecial"))}</p>\n'
        st = m.get("stars")
        if st:
            b += '<div class="stars">' + star_row(st.get("weapons", []), ["베기", "타격", "탄"]) + star_row(st.get("elements", []), ["화", "수", "뇌", "용"]) + star_row(st.get("statuses", []), ["독", "마비", "수면"]) + "</div>\n"
        kv = []
        rg = m.get("rage")
        if rg: kv.append(f'분노 시: 공격 ×{H(S(rg,"attack"))} · 방어 ×{H(S(rg,"defense"))} · 속도 ×{H(S(rg,"speed"))}')
        sz = m.get("sizes")
        if isinstance(sz, dict) and sz.get("base"): kv.append(f'크기: 기준 {H(sz["base"])} · 은관 ≥{H(sz.get("silver"))} · 금관 ≥{H(sz.get("gold"))} cm')
        if kv: b += '<p class="kv">' + "　".join(kv) + "</p>\n"
        if m.get("hitzones"):
            b += "<h3>육질</h3>" + hitzones(m["hitzones"])
            for alt in m.get("hitzonesAlt", []):
                b += f'<h4>{T(S(alt,"japanese"))}</h4>' + hitzones(alt.get("hitzones", []))
        if m.get("status"):
            b += "<h3>상태이상</h3>" + Table("st", "상태", "내성 (1회째 → 이후)", "지속 시간(초)", "축적 감소 (양/초)", "피해")
            for t in m["status"]:
                nm = ST_NAME.get(S(t, "name"), H(S(t, "title")))
                if t.get("immune"): b += Tr(nm, "무효", "-", "-", "-"); continue
                tol = t.get("tolerance") or []
                b += Tr(nm, H(" → ".join(str(x) for x in tol)) or "-", Num(S(t, "duration")), Num(S(t, "recovery")), Num(S(t, "damage")))
            b += TEND
        if m.get("carves"):
            cc = []
            for k in ("carveCount", "tailCarveCount", "backCarveCount"):
                if S(m, k): cc.append({"carveCount": "본체", "tailCarveCount": "꼬리", "backCarveCount": "등"}[k] + f" {H(S(m,k))}회")
            b += "<h3>갈무리" + (f' <span class="meta">({" · ".join(cc)})</span>' if cc else "") + '</h3><div class="cols">'
            for r in m["carves"]:
                b += f'<div class="col"><h4>{RANK_KO.get(S(r,"rank"), H(S(r,"rank")))}</h4>'
                for s in r.get("sources", []): b += reward_table(T(S(s, "japanese")), s.get("materials", []))
                b += "</div>"
            b += "</div>\n"
        if m.get("stats"):
            b += '<h3>레벨별 체력・배율</h3><p class="meta">퀘스트마다 정해진 레벨이 쓰입니다. 공격・방어는 기본값에 곱하는 배율(방어가 낮을수록 잘 들어감).</p>' + Table("st", "레벨", "체력", "공격", "방어")
            for x in m["stats"]: b += Tr(H(S(x, "l")), H(S(x, "h")), "×" + H(S(x, "a")), "×" + H(S(x, "d")))
            b += TEND
        if m.get("attacks"):
            b += "<h3>공격</h3>" + Table("st", "이름", "공격력", "충격", "기절치", "속성")
            for t in m["attacks"]:
                b += Tr(TJ(S(t, "japanese"), where="attack"), Num(S(t, "attack")), Num(S(t, "impact")), Num(S(t, "knockout")), AttrChip(S(t, "attribute")) if S(t, "attribute") else "-")
            b += TEND
        pops.append(Js(mid) + ":" + Js(b))
    s = head("bestiary.html", "몬스터 도감", "종족별 탭에서 원하는 몬스터를 선택하세요. 몬스터 이미지를 클릭하면 생태, 약점, 육질, 상태이상, 갈무리, 레벨별 체력 및 공격 정보를 확인할 수 있습니다.")
    s += SearchBox("몬스터 이름 찾기") + '<div class="vtabs wtabs">'
    for i, n in enumerate(names): s += TabBtn("data-c", i, f'{n} <span class="cnt">{len(tiles[i])}</span>')
    s += "</div>\n"
    for i, n in enumerate(names): s += f'<section class="wcls{Off(i)}" data-c="{i}"><h2>{n}</h2><div class="mongrid">{"".join(tiles[i])}</div></section>\n'
    if tiles[-1]: s += f'<section class="wcls off" data-c="{len(names)}"><div class="mongrid">{"".join(tiles[-1])}</div></section>'
    s += Popup(True) + "<script>window.WD={" + ",".join(pops) + "};</script>\n"
    write("bestiary.html", s + foot())
