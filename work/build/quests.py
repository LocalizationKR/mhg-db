"""퀘스트 페이지: 마을 / 집회소 / 훈련소 / 이벤트"""
import re
from common import *
import bestiary

CAT = {"villageQuests": "마을", "townQuests": "집회소", "trainingQuests": "훈련소", "eventQuests": "이벤트"}
CAT_ICON = {"villageQuests": ("green", "ticket"), "townQuests": ("yellow", "ticket"), "trainingQuests": ("white", "sns"), "eventQuests": ("red", "ticket")}
TOWN_RANK = {"low": "하위", "high": "상위", "g": "G급"}
TYPE = {"hunt": "토벌", "capture": "포획", "gather": "납품", "slay": "토벌"}
PART = {"head": "머리", "wings": "날개", "comb": "볏", "chest": "가슴", "horns": "뿔", "horn": "뿔", "both of": "", "left shoulder": "왼쪽 어깨",
        "right shoulder": "오른쪽 어깨", "back": "등", "stomach": "배", "eye": "눈", "horns once": "뿔 1회", "horns twice": "뿔 2회"}
EN = {}
QLINK = {}  # 일본어 퀘스트 이름 → quests.html#id

def mon_en(n):
    j = EN.get(n); return MLink(j, T(j)) if j else H(n)

def reward_cat(c):
    if not c: return "보수"
    m = re.fullmatch(r"Break (both of )?(.+?)'s (.+)", c)
    if m:
        part = PART.get(m.group(3), m.group(3))
        return f"부위 파괴: {mon_en(m.group(2))} " + ("양쪽 " if m.group(1) else "") + H(part)
    m = re.fullmatch(r"(.+?)'s (.+)", c)
    if m: return f"부위 파괴: {mon_en(m.group(1))} {H(PART.get(m.group(2), m.group(2)))}"
    m = re.fullmatch(r"Clear Round #(\d+)", c)
    if m: return f"{m.group(1)}라운드 클리어"
    m = re.fullmatch(r"Slay (\d+) or more", c)
    if m: return f"{m.group(1)}마리 이상 토벌"
    m = re.fullmatch(r"Hunt (\d+) or more (.+)", c)
    if m: return f"{mon_en(m.group(2))} {m.group(1)}마리 이상 수렵"
    m = re.fullmatch(r"Deliver (\d+) to (\d+) Well-Done Steaks", c)
    if m: return f"잘 구운 고기 {m.group(1)}~{m.group(2)}개 납품"
    m = re.fullmatch(r"Deliver at least (\d+) Well-Done Steaks", c)
    if m: return f"잘 구운 고기 {m.group(1)}개 이상 납품"
    return P(c)

def num(v):
    return "??" if str(v) in ("??", "") else Money(v)

def stars(n):
    try: return "⭐" * int(n)
    except (TypeError, ValueError): return ""

def groups():
    """(카테고리 키, 그룹 제목, 그룹 별, 퀘스트 목록) 차례로 — 퀘스트 id 는 q-카테고리-그룹-순번"""
    out = []
    for c in load("quests"):
        key = S(c, "category")
        for gi, r in enumerate(c["ranks"]):
            if key == "trainingQuests":
                title = T(S(r, "monsterJapanese")) + " " + "★" * S(r, "level").count("&starf;")
            elif r.get("urgent"): title = "긴급"
            elif key == "townQuests": title = f'★{S(r,"stars")} {TOWN_RANK.get(S(r,"category"), "")}' + (f' <span class="meta">HR {H(S(r,"ranks"))}</span>' if S(r, "ranks") else "")
            else: title = f'★{S(r,"stars")}'
            out.append((key, gi, title, r))
    return out

def qid(key, gi, n): return f"q-{key[:-6]}-{gi}-{n}"

# 위키 JSON 은 같은 자리의 아종・희소종 퀘스트를 원종 퀘스트 이름으로 묶어 둠 → 게임 텍스트(퀘스트 목표)로 확인한 실제 이름
RENAME = {
    # 리오레이아 아종 (桜)
    ("砂漠に舞う女王", "桜リオレイアの討伐"): "砂漠に咲く桜", ("雌火竜リオレイアを倒せ！", "桜リオレイアの討伐"): "桜色の雌火竜を倒せ！",
    ("ジャングルの女王", "桜リオレイアの討伐"): "桜舞う密林", ("激闘！雌火竜リオレイア", "桜リオレイアの討伐"): "桜色の雌火竜",
    # 리오레우스 아종 (蒼)
    ("リオレウス討伐指令", "蒼リオレウスの討伐"): "蒼き火竜の咆哮", ("噴煙まとう王者", "蒼リオレウスの討伐"): "蒼火竜の領域",
    ("激闘！雄火竜リオレウス", "蒼リオレウスの討伐"): "激闘！蒼の火竜",
    # 이ャンクック/ゲリョス/フルフル 아종
    ("怪鳥イャンクック襲来！", "青イャンクックの討伐"): "青き怪鳥、襲来！", ("密林の大怪鳥", "青イャンクックの討伐"): "密林の青怪鳥",
    ("毒の怪鳥、ゲリョス現る！", "紫ゲリョスの討伐"): "紫色の毒怪鳥", ("湿地帯の毒怪鳥", "紫ゲリョスの討伐"): "紫毒鳥の暴走",
    ("ゲリョスを討伐せよ！", "紫ゲリョスの討伐"): "立ちこめる紫の瘴気",
    ("洞窟に潜む影", "赤フルフルの討伐"): "沼地に降り立つ赤い影", ("闇の中の飛竜", "赤フルフルの討伐"): "密林に走る赤い稲妻",
    ("雷撃の二重奏", "赤フルフル２頭の討伐"): "恐怖！沼地の怪談",
    # 가노토토스/디아블로스/그라비모스/모노블로스 아종
    ("密林の水竜", "翠ガノトトスの討伐"): "水中に沈みし翡翠", ("双魚竜", "翠ガノトトス２頭の討伐"): "翠色の津波",
    ("死闘！角竜ディアブロス", "黒ディアブロスの討伐"): "黒き角竜の猛攻", ("火山地帯の激闘", "黒グラビモスの討伐"): "火山の黒き鎧",
    ("灼熱の双璧", "黒グラビモス２頭の討伐"): "黒のカタクラフト", ("決戦！一角竜モノブロス", "白モノブロスの討伐"): "白き一角竜の猛り",
    # 희소종
    ("ジャングルの女王", "金リオレイアの討伐"): "幻の金竜を探して", ("リオレウス討伐指令", "銀リオレウスの討伐"): "森と丘の銀竜",
    ("天と地の怒り", "金リオレイアと銀リオレウスの討伐"): "右手に火輪、左手に月輪"}
NAMEFIX = {"初めてのモンスター討伐": "初めてのモンスター討伐！"}

# 게임 코드(퀘스트 표시 판정 0x80040390)에서 찾은 출현 조건 (한글패치 작업, 12-14). 크기 기록(%) 해석은 코드 기준
LAO = "리오레우스 크기 : 1857.5 이상 토벌 기록(은관)이 있으면 출현"; LAI = "리오레이아 크기 : 1941.8 이상 토벌 기록(은관)이 있으면 출현"  # 기준 크기 ×114% / ×118% = 은관 경계
COND_EXTRA = {("villageQuests", 5, "激闘！蒼の火竜"): LAO, ("villageQuests", 5, "砂漠に咲く桜"): LAI,
              ("villageQuests", 5, "桜色の雌火竜を倒せ！"): LAI,
              ("townQuests", 5, "蒼き火竜の咆哮"): LAO, ("townQuests", 5, "桜舞う密林"): LAI,
              ("villageQuests", 3, "大怪鳥イャンクックを倒せ！"): "「밀림의 대괴조」 클리어 후 출현"}

def _fix(q):
    """게임 텍스트와 대조해 위키 JSON 의 퀘스트 이름・목표 오류 바로잡기"""
    j, g = S(q, "japanese"), S(q, "goalJapanese")
    lm = [S(m, "n") for m in q.get("largeMonsters", [])]
    if j == "４本の角" and lm == ["Diablos"]: q["goalJapanese"] = g = "ディアブロス２頭の討伐"   # 원종 2마리 퀘스트
    if j == "４本の角" and g == "黒ディアブロス２頭の討伐": q["japanese"] = "４つの巨塔"
    if j == "灰水晶の原石を採掘せよ！": q["goalJapanese"] = "灰水晶の原石３つを納品"
    if (j, g) in RENAME: q["japanese"] = RENAME[(j, g)]
    if j in NAMEFIX: q["japanese"] = NAMEFIX[j]

def init_links():
    EN.update(bestiary.en_map())
    for key, gi, title, r in groups():
        for q in r["quests"]: _fix(q)
    for key, gi, title, r in groups():
        for n, q in enumerate(r["quests"]):
            j = S(q, "japanese")
            if j and j not in QLINK: QLINK[j] = f"quests.html#{qid(key, gi, n)}"
            if j and S(q, "goalJapanese"):
                k2 = (j, S(q, "goalJapanese")); u = f"quests.html#{qid(key, gi, n)}"
                if k2 not in bestiary.GLINK or (key == "townQuests" and S(r, "category") == "g"): bestiary.GLINK[k2] = u

def quest(q, id_, key, r):
    st = S(q, "stars") or S(r, "stars")
    title = T(S(q, "japanese"), "quest") if S(q, "japanese") else T(S(q, "weaponJapanese"))
    s = f'<details class="q" id="{id_}"><summary><span class="qs">{stars(st) if key != "trainingQuests" else IcoCls(S(q,"weaponIcon"))}</span><span class="qt"><b>{title}</b>{" 🗝️" if q.get("key") else ""}@@LOCK@@</span>'
    meta = []
    if S(q, "areaJapanese") or S(r, "areaJapanese"): meta.append(T(S(q, "areaJapanese") or S(r, "areaJapanese")))
    if S(q, "time") not in ("", "??"): meta.append(f'{H(S(q,"time"))}분')
    if "fee" in q: meta.append("계약금 " + num(S(q, "fee")))
    if "reward" in q: meta.append("보수 " + num(S(q, "reward")))
    if S(q, "hrp") not in ("", "??"): meta.append(f'HRP {H(S(q,"hrp"))}')
    s += f'<span class="qm">{" · ".join(meta)}</span></summary>\n<div class="qb">'
    if S(q, "goalJapanese"): s += f'<p class="goals"><span class="gl">{TYPE.get(S(q,"type"), "목표")}</span> {TJ(S(q,"goalJapanese"), where="goal")}</p>'
    cond = []
    if q.get("key"): cond.append("🗝️ 키 퀘스트 (클리어하면 긴급 퀘스트가 열림)")
    if S(q, "hrRequire"): cond.append(f'🎖️ HR {H(S(q,"hrRequire"))} 이상')
    if S(q, "hrRange"): cond.append(f'🎖️ HR {H(S(q,"hrRange"))}')
    ce = COND_EXTRA.get((key, int(st) if str(st).isdigit() else st, S(q, "japanese")))
    if ce: cond.append("🔓 " + ce)
    if S(q, "prerequisitesJapanese"): cond.append("🔓 " + T(S(q, "prerequisitesJapanese")))
    elif S(q, "prerequisites"): cond.append("🔓 " + P(S(q, "prerequisites")))
    if S(q, "detailsJapanese") == "防具未装備": cond.append("⚠️ " + T("防具未装備"))
    rare = S(q, "japanese") in ("森と丘の銀竜", "幻の金竜を探して", "右手に火輪、左手に月輪")
    if rare: cond.append("🔓 희소종 출현 조건 필요 (아래 참고)")
    s = s.replace("@@LOCK@@", ' <span title="출현 조건이 있는 퀘스트">🔒</span>' if any(c.startswith("🔓") for c in cond) else "", 1)
    if cond: s += '<p class="qcond"><b>조건</b> ' + '<span class="sep">·</span>'.join(cond) + "</p>"
    info = []
    lm = q.get("largeMonsters") or []
    if lm: info.append("대형 몬스터: " + ", ".join(mon_en(S(x, "n")) + (f' ×{H(S(x,"q"))}' if S(x, "q") else "") for x in lm))
    if S(q, "minSize"): info.append(f'크기 배율 {H(S(q,"minSize"))}~{H(S(q,"maxSize"))}')
    if S(q, "penalty") not in ("", "??"): info.append("실패 시 벌금 " + Money(S(q, "penalty")))
    if S(q, "clientJapanese"): info.append(T(S(q, "clientJapanese")))
    if S(q, "index"): info.append(f'<span class="meta">ID {H(S(q,"index"))}</span>')
    if info: s += '<p class="kv">' + " · ".join(info) + "</p>"
    if rare: s += bestiary.rare_unlock()
    if S(q, "detailsJapanese") and S(q, "detailsJapanese") != "防具未装備": s += f'<p class="note">{T(S(q,"detailsJapanese"))}</p>'
    for nt in ([S(q, "notes")] if S(q, "notes") else []) + ([S(r, "note")] if S(r, "note") and key == "trainingQuests" else []): s += f'<p class="note">{P(nt)}</p>'
    # 몬스터 체력 (퀘스트 레벨)
    hp = [x for x in lm if x.get("stats")]
    if hp:
        s += '<table class="rw"><caption>몬스터 체력・배율 <span class="meta">(값이 여럿이면 위키에 실린 후보 모두)</span></caption>'
        for x in hp:
            s += f'<tr><td>{mon_en(S(x,"n"))}</td><td>' + " / ".join(f'{H(S(t,"h"))} <span class="meta">공×{H(S(t,"a"))} 방×{H(S(t,"d"))}</span>' for t in x["stats"]) + "</td></tr>"
        s += "</table>"
    s += '<div class="cols">'
    if q.get("supplies"):
        s += '<div class="col"><table class="rw"><caption>지급품</caption>' + "".join(f'<tr><td>{ILink(S(d,"japanese"), T(S(d,"japanese")))}</td><td class="num">{H(S(d,"quantity"))}</td></tr>' for d in q["supplies"]) + "</table></div>"
    for rw in q.get("rewards", []):
        s += f'<div class="col"><table class="rw"><caption>{reward_cat(S(rw,"rewardCategory"))}</caption>'
        for d in rw.get("materials", []):
            j = S(d, "japanese"); qn = S(d, "quantity")
            s += f'<tr><td>{ILink(j, IcoCls(ITEM_ICON.get(j, "")) + TJ(j, (" ×" + H(qn)) if qn not in ("", "n/a", "1") else "", "reward"))}</td><td class="num">{H(S(d,"percent"))}%</td></tr>'
        s += "</table></div>"
    return s + "</div></div></details>\n"

def build():
    gs = groups()
    s = head("quests.html", "퀘스트 목록", "퀘스트 항목을 클릭하면 목표・수행 조건・몬스터 체력・보수 등 상세 정보를 확인 할 수 있습니다.<br>🗝️ 표시가 있는 퀘스트는 키 퀘스트, 🔒 표시가 있는 퀘스트는 출현 조건이 필요한 퀘스트입니다.", True)
    cats = []
    for key, gi, title, r in gs:
        if key not in cats: cats.append(key)
    s += '<div class="gtabs vill" data-g="cat">'
    for i, key in enumerate(cats):
        n = sum(len(r["quests"]) for k, _, _, r in gs if k == key)
        c, k = CAT_ICON[key]
        s += f'<button type="button" data-t="{i}"' + (' class="on"' if i == 0 else "") + f'>{Ico(c, k)}<span>{CAT[key]}</span><span class="cnt">{n}</span></button>'
    s += "</div>\n"
    for i, key in enumerate(cats):
        mine = [(gi, t, r) for k, gi, t, r in gs if k == key]
        s += f'<section class="gpanel vill{Off(i)}" data-g="cat" data-t="{i}"><h2 class="villh">{CAT[key]}</h2>'
        if key == "trainingQuests": s += '<p class="note">훈련소 퀘스트는 무기를 골라 도전합니다. 몬스터마다 무기 종류별 보수(코인・티켓)가 다릅니다.</p>'
        s += f'<div class="gtabs" data-g="g-{key}">'
        for j, (gi, t, r) in enumerate(mine): s += TabBtn("data-t", j, f'{t} <span class="cnt">{len(r["quests"])}</span>')
        s += "</div>\n"
        for j, (gi, t, r) in enumerate(mine):
            s += f'<section class="grp gpanel{Off(j)}" data-g="g-{key}" data-t="{j}"><h2>{t}</h2>\n'
            if key == "villageQuests" and str(S(r, "stars")) == "5": s += '<p class="note">★5 퀘스트 12개 중 9개는 처음부터 나오고, 「격투! 창화룡」・「사막에 핀 벚꽃」・「벚꽃 자화룡 토벌!」 3개는 리오레우스/리오레이아 은관 크기 토벌 기록이 있어야 나옵니다.</p>'
            for n, q in enumerate(r["quests"]): s += quest(q, qid(key, gi, n), key, r)
            s += "</section>\n"
        s += "</section>\n"
    write("quests.html", s + foot())
