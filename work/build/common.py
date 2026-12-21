"""공통 도우미: 사전, 글자, 틀(머리·꼬리), 표 조각. MH2 DB(GuideBuild.cs)의 구조를 그대로 옮김."""
import html, json, os, re
import dictko as D

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "guide")
JSON_DIR = os.environ.get("MHG_JSON", os.path.join(ROOT, "work", "input", "json"))
INPUT = os.environ.get("MHG_INPUT", os.path.join(ROOT, "work", "input"))
HERE = os.path.dirname(__file__)

SITE = "몬스터헌터G (Wii) DB"
VER = "20261222"  # 스타일을 바꾸면 올린다 (브라우저에 남은 예전 스타일 방지)
MISS = {}  # 사전에 없는 일본어 → 어디서

_cache = {}
def load(name):
    if name not in _cache:
        with open(os.path.join(JSON_DIR, name + ".json"), encoding="utf-8") as f:
            _cache[name] = json.load(f)
    return _cache[name]

def init_dict():
    D.load_all(os.path.join(INPUT, "mhg_trans"), os.path.join(INPUT, "mh2_dict.tsv"),
               [os.path.join(HERE, "terms_mhg.tsv"), os.path.join(INPUT, "terms_manual_mh2.tsv")],
               os.path.join(INPUT, "mh2_trans"))
    load_prose()

# ---------- 글자 ----------
def H(s):
    return html.escape("" if s is None else str(s), quote=True)

def S(d, k):
    v = d.get(k) if isinstance(d, dict) else None
    return "" if v is None else str(v)

def Tk(ja, where=""):
    if not ja: return ""
    v = D.get(ja)
    if v is None:
        MISS.setdefault(ja, where); return ja
    return v

def T(ja, where=""): return H(Tk(ja, where))

def NB(k):
    """이름 줄바꿈: 띄어쓰기・【・=・「 자리에서만 끊고, 8글자 넘게 붙은 덩어리는 가운데에서 끊는다"""
    parts = re.split(r"(\s+|(?=【)|(?<==)|(?<=・))", k or "")
    out = ""
    for p in parts:
        if not p: continue
        if re.fullmatch(r"\s+", p): out += " "; continue
        h = H(p[:(len(p)+1)//2]) + "<wbr>" + H(p[(len(p)+1)//2:]) if len(p) >= 8 and not p.startswith("【") else H(p)
        if out and not out.endswith(" "): out += "<wbr>"
        out += h
    return out

def TJ(ja, after="", where=""):
    """한글 + 작은 일본어"""
    if not ja: return after
    k = Tk(ja, where)
    return NB(k) + after + (' <span class="ja">' + H(re.sub(r"<[^>]+>", "", ja)) + "</span>" if k != ja else "")

# 영어 설명문 → 한국어 (prose_ko.tsv, 공략 전용 번역)
PROSE = {}
MISS_PROSE = set()
def load_prose():
    PROSE.clear()
    p = os.path.join(HERE, "prose_ko.tsv")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            c = line.rstrip("\n").split("\t")
            if len(c) >= 2 and c[0] != "en": PROSE[c[0].strip()] = c[1]

def P(en):
    if not en: return ""
    t = str(en).strip()
    if t in PROSE: return PROSE[t]
    if re.fullmatch(r"[-+0-9.,:%/ ×x&;<>=()]*", t): return t
    MISS_PROSE.add(t)
    return H(t)

def Num(s): return "-" if s in ("", None) else H(s)
def Money(s):
    try: return f"{int(s):,}z"
    except (TypeError, ValueError): return Num(s)
def Sign(q):
    try:
        n = int(str(q).replace("+", "")); return ("+" if n > 0 else "") + str(n)
    except ValueError: return H(q)

def Js(s):
    return json.dumps(s, ensure_ascii=False).replace("</", "<\\/")

def write(name, text):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f: f.write(text)

# ---------- 틀 ----------
NAV = [("index.html", "홈"), ("weapons.html", "무기"), ("armor.html", "방어구"), ("armor-skills.html", "스킬"),
       ("items.html", "아이템"), ("bestiary.html", "몬스터"), ("quests.html", "퀘스트"), ("maps.html", "지역"),
       ("meals.html", "식사"), ("simulator.html", "장비 시뮬"), ("patch.html", "한글 패치")]
FAV = '<link rel="icon" type="image/png" sizes="32x32" href="images/favicon-32.png"><link rel="icon" type="image/png" sizes="16x16" href="images/favicon-16.png"><link rel="apple-touch-icon" href="images/apple-touch-icon.png">'
CSP = "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'self' file:; script-src 'self' 'unsafe-inline' file:; style-src 'self' 'unsafe-inline' file:; img-src 'self' data: file: https://acropils.goatcounter.com; font-src 'self' data: file:; connect-src 'self' https://hitscounter.dev https://acropils.goatcounter.com; worker-src 'self' blob:; object-src 'none'; base-uri 'self'; form-action 'none'\">"

def topbar(file):
    nav = "".join(f'<a href="{h}"' + (' class="on"' if h == file else "") + f">{n}</a>" for h, n in NAV)
    return f'<header class="top"><div class="wrap"><a class="logo" href="index.html"><img src="images/apple-touch-icon.png" alt="">{SITE}</a><nav>{nav}</nav></div></header>'

def head(file, title, sub=None, search=False, extra_head=""):
    s = ('<!doctype html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n'
         + CSP + "\n" + FAV + "\n" + f"<title>{H(title)} | {SITE}</title>\n" if title != SITE else
         '<!doctype html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n'
         + CSP + "\n" + FAV + "\n" + f"<title>{SITE}</title>\n")
    s += '<link rel="stylesheet" href="assets/guide.css?v=' + VER + '">\n<link rel="stylesheet" href="assets/icons.css">\n<script src="assets/theme.js?v=' + VER + '"></script>\n' + extra_head + "</head><body>\n"
    s += topbar(file) + '\n<main class="wrap">\n<h1>' + H(title) + "</h1>\n"
    if sub: s += f'<p class="sub">{sub}</p>\n'
    s += '<div class="tools">'
    if search: s += '<input id="q" type="search" placeholder="검색 (이름・소재・스킬…)" autocomplete="off"><span id="qn"></span>'
    return s + "</div>\n"

FOOTER = ('<footer>자료: <a href="https://wiki.mholdschool.com/mhg/">Monster Hunter Oldschool MHG Wiki</a> (mmPotato 「モンスターハンターＧ解析」 등)<br>'
          '용어는 Wii 「몬스터헌터G」 한글 패치 표기를 따랐습니다. 아이콘은 같은 위키의 것입니다.<br>\n'
          '글꼴: <a href="fonts/LICENSE_SpoqaHanSansNeo.txt">Spoqa Han Sans Neo</a>, 영문 <a href="fonts/LICENSE_WantedSans.txt">Wanted Sans</a>, '
          '제목 <a href="fonts/LICENSE_BlackHanSans.txt">Black Han Sans</a>, 일본어 <a href="fonts/LICENSE_MPLUSRounded1c.txt">M PLUS Rounded 1c</a> (SIL Open Font License 1.1). 게임 이름・용어의 권리는 CAPCOM 에 있습니다. 비영리 팬 공략입니다.</footer>')
def foot(scripts=""):
    return "\n" + FOOTER + "\n</main>\n" + scripts + '<script src="assets/guide.js"></script>\n</body></html>\n'

# ---------- 공통 조각 ----------
ATTR = {"fire": ("화", "fire"), "water": ("수", "water"), "thunder": ("뇌", "thunder"), "ice": ("빙", "ice"), "dragon": ("용", "dragon"),
        "poison": ("독", "poison"), "paralysis": ("마비", "para"), "sleep": ("수면", "sleep")}
def AttrChip(a, val=""):
    if not a: return "-"
    v = ATTR.get(a.lower(), (a, ""))
    return f'<span class="el {v[1]}">{v[0]}' + (" " + H(val) if val not in ("", None) else "") + "</span>"

RAR_COL = ["white", "white", "purple", "yellow", "pink", "green", "blue", "red", "cyan", "orange", "gray"]
def RC(r):
    try: n = int(r); return RAR_COL[n] if 0 <= n < len(RAR_COL) else "white"
    except (TypeError, ValueError): return "white"
def Rar(r): return "-" if r in ("", None) else f'<span class="rar r{H(r)}">{H(r)}</span>'
def Ico(color, kind, extra=""): return f'<i class="ico {color}-icon {kind}-icon{extra}"></i>'
def IcoCls(cls, extra=""): return f'<i class="ico {H(cls)}{extra}"></i>' if cls else ""

ITEM_LINK, MON_LINK, ITEM_ICON = {}, {}, {}
def build_links():
    for it in load("items"):
        j = S(it, "japanese")
        if j and j not in ITEM_LINK: ITEM_LINK[j] = "items.html#item-" + S(it, "index"); ITEM_ICON[j] = S(it, "icon")
    for m in load("monsters"):
        j = S(m, "japanese")
        if j and j not in MON_LINK: MON_LINK[j] = "bestiary.html#w-" + S(m, "id")

def ILink(ja, inner):
    u = ITEM_LINK.get(ja); return f'<a class="xlink" href="{u}">{inner}</a>' if u else inner
def MLink(ja, inner):
    u = MON_LINK.get(ja); return f'<a class="xlink" href="{u}">{inner}</a>' if u else inner

def MatJ(d): return S(d, "j") or S(d, "japanese")
def Mats(lst, where="mat"):
    if not lst: return ""
    out = []
    for d in lst:
        q = S(d, "q") or S(d, "quantity"); jn = MatJ(d)
        out.append('<span class="mat">' + ILink(jn, IcoCls(ITEM_ICON.get(jn, "")) + TJ(jn, (" ×" + H(q)) if q else "", where)) + "</span>")
    return " ".join(out)

SHARP_COL = ["red", "orange", "yellow", "green", "blue", "white", "purple"]
def SharpBar(lv, cls, full=120):
    if not lv: return ""
    s = f'<span class="sh {cls}">'; prev = 0
    for i, v in enumerate(lv):
        w = int(v) - prev; prev = int(v)
        if w > 0: s += f'<i class="{SHARP_COL[min(i, 6)]}" style="width:{w*100/full:.2f}%"></i>'.replace(".00%", "%")
    return s + "</span>"

def Cols(cls, minw, pct, *heads):
    s = f'<div class="tw"><table class="{cls} fixed" style="min-width:{minw}px"><colgroup>' + "".join(f'<col style="width:{x}%">' for x in pct)
    return s + "</colgroup><thead><tr>" + "".join(f"<th>{h}</th>" for h in heads) + "</tr></thead><tbody>\n"
def Table(cls, *heads):
    return f'<div class="tw"><table class="{cls}"><thead><tr>' + "".join(f"<th>{h}</th>" for h in heads) + "</tr></thead><tbody>\n"
TEND = "</tbody></table></div>\n"
def Tr(*cells, attrs=""): return f"<tr{attrs}>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>\n"
def Slug(s): return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")
def Off(i): return "" if i == 0 else " off"
def TabBtn(attr, i, inner): return f'<button type="button" {attr}="{i}"' + (' class="on"' if i == 0 else "") + f">{inner}</button>"
def SearchBox(ph): return f'<div class="tools wtools"><input id="wq" type="search" placeholder="{ph}" autocomplete="off"><span id="wqn"></span></div>'
def Popup(wide=False):
    return '<div id="wpop"' + (' class="wide"' if wide else "") + ' hidden><div class="wp-box" role="dialog" aria-modal="true"><button type="button" class="wp-x" aria-label="닫기">✕</button><div class="wp-body"></div></div></div>\n'

def HR(rank):
    try: n = int(rank)
    except (TypeError, ValueError): return ""
    return f"HR {n} 이상" if n > 0 else ""

def EffD(d):
    """스킬 단계 효과 「(1 min, 30 sec)」 같은 짧은 영어 → 한국어 (글자만, 이스케이프 전)"""
    if not d: return ""
    d = html.unescape(re.sub(r"<sup>1</sup>/<sub>3</sub> chance \+25 from recovery items", "회복 아이템 사용 시 1/3 확률로 +25 추가", d))
    d = re.sub(r"<[^>]+>", "", d)
    d = re.sub(r"(\d+) min", r"\1분", d); d = re.sub(r"([\d.]+) sec", r"\1초", d)
    d = d.replace("× faster", "배 빠름").replace("× slower", "배 느림")
    return d
