"""홈"""
from common import *

ZIP = "https://github.com/LocalizationKR/mhg-db/releases/latest/download/MHG_Wii_Korean_Patch.zip"

# 큰 그림 메뉴: 주소, 그림, 이름, 설명, 검색 자료의 분류(개수 표시)
BIG = [
    ("bestiary.html", "images/monsters/gold_rathian.jpg", "몬스터", "생태, 약점, 육질, 갈무리", "몬스터", "종"),
    ("quests.html", "images/home/quest.webp", "퀘스트", "목표, 보수, 출현 조건", "퀘스트", "개"),
    ("maps.html", "images/maps/jungle.gif", "지역 채집", "지도에서 찾는 등급별 채집 아이템", None, ""),
]
CARDS = [
    ("weapons.html", Ico("white", "great-sword"), "무기", "강화 트리와 성능, 소재"),
    ("armor.html", Ico("white", "torso"), "방어구", "레어별 세트와 스킬 합계"),
    ("armor-skills.html", Ico("cyan", "gem"), "스킬", "발동 포인트와 실제 효과"),
    ("items.html", Ico("green", "jar"), "아이템", "효과, 가격, 입수 방법"),
    ("meals.html", Ico("orange", "meat"), "식사", "식재료와 조합 효과"),
]
STRIP = ["yian-kut-ku", "rathian", "rathalos", "khezu", "basarios", "gravios", "diablos", "monoblos", "kirin", "lao-shan-lung", "fatalis", "crimson-fatalis"]
QUICK = [
    ("quests.html", "🔒 출현 조건이 있는 퀘스트"), ("bestiary.html#w-silver-rathalos", "리오레우스 희소종 퀘스트 받는 방법"),
    ("armor.html#special", "특수 피어스 얻는 법"), ("meals.html#ing-index", "식재료 얻는 곳"),
]

STYLE = """<link rel="stylesheet" href="assets/home.css?v=""" + VER + """">
"""

N = "https://namu.wiki/w/"
CONV = f"""<dialog id="conv" class="convdlg" onclick="if(event.target===this)this.close()"><div class="convin">
<button type="button" class="convx" onclick="this.closest('dialog').close()" aria-label="닫기">✕</button>
<h3>Wii판에서 추가된 편의성</h3>
<p><a href="{N}Wii" target="_blank" rel="noopener">Wii</a>판은 <a href="{N}%EB%AA%AC%EC%8A%A4%ED%84%B0%20%ED%97%8C%ED%84%B0%20%ED%8F%AC%ED%84%B0%EB%B8%94%20%EC%84%B8%EC%BB%A8%EB%93%9C%20G" target="_blank" rel="noopener">몬스터 헌터 포터블 세컨드 G</a>의 시스템이 상당히 반영되었다.</p>
<ul>
<li>우측 스틱으로 시점 이동이 가능해졌다.</li>
<li>마을에서 식사가 가능해졌다.</li>
<li>입수한 아이템을 아이템 상자에 보내기 기능 추가, 상자 내에서 조합 기능 추가.</li>
<li>무기 모션의 추가.<ul><li>대검의 모아 공격, 한손검의 발도 아이템 사용, 랜스의 3연속 스탭 등</li></ul></li>
<li>덩굴 타고 오르기 등 행동 중 스테미너를 소모해서 빠르게 올라갈 수 있다.</li>
<li><a href="{N}%ED%91%B8%EA%B8%B0" target="_blank" rel="noopener">푸기</a>에게 먹이를 주면 아이템을 모아오고 촌장 퀘스트로 얻는 옷을 변경해 소재의 종류를 결정할 수 있다.</li>
<li>마을 퀘스트에 소재 투어가 추가되었다.</li>
</ul>
<p class="convsrc">출처: 나무위키</p></div></dialog>
"""
CONV_BTN = """<button type="button" class="convbtn" onclick="document.getElementById('conv').showModal()">편의성</button>"""
CONV_CSS = """<style>
.convbtn { font: inherit; font-weight: 700; color: var(--acc); background: none; border: 0; border-bottom: 1px dashed var(--acc); padding: 0; cursor: pointer; }
.convdlg { max-width: 640px; width: calc(100% - 32px); background: var(--card); color: var(--ink); border: 1px solid var(--acc); border-radius: 10px; padding: 0; }
.convdlg::backdrop { background: rgba(0,0,0,.6); }
.convin { position: relative; padding: 18px 22px; line-height: 1.8; }
.convin h3 { font-size: 20px; margin: 0 0 8px; color: var(--acc); } .convin ul { padding-left: 20px; margin: 6px 0; }
.convx { position: absolute; top: 10px; right: 12px; background: none; border: 1px solid var(--line); color: var(--ink); border-radius: 6px; cursor: pointer; padding: 2px 8px; }
.convsrc { color: var(--sub); font-size: 12px; margin: 8px 0 0; }
</style>
"""

def build(count):
    names = {S(m, "id"): Tk(S(m, "japanese")) for m in load("monsters")}
    s = head("index.html", SITE, extra_head=STYLE + CONV_CSS)
    s = s[:s.index('<main class="wrap">')] + '<main class="wrap home">\n'
    s += f'''<section class="hero"><div class="art" aria-hidden="true"><img src="images/home/title.webp" alt="" width="1600" height="884" fetchpriority="high"></div>
<div class="hin"><h1>몬스터헌터G<br>(Wii) DB</h1>
<p>이 게임을 즐기는 분들의 플레이에 도움을 드리기 위한<br>한국어 Wiki 사이트입니다.</p>
<div class="find"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg>
<input id="hs" type="search" placeholder="몬스터, 퀘스트, 장비, 아이템 이름" aria-label="사이트 전체 검색" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="hsr"><div id="hsr" role="listbox" aria-label="검색 결과" hidden></div></div>
</div></section>
'''
    s += '<div class="big">'
    for href, img, t, d, k, unit in BIG:
        c = f"<em>{count[k]}{unit}</em>" if k else ""
        s += f'<a href="{href}"' + (' class="mapt"' if img.endswith(".gif") else "") + f'><img src="{img}" alt=""><span><b>{t}{c}</b>{d}</span></a>\n'
    s += '</div>\n<div class="mini">'
    for href, ico, t, d in CARDS: s += f'<a href="{href}">{ico}<span><b>{t}</b>{d}</span></a>\n'
    s += '</div>\n<section class="hsec"><h2>몬스터 바로 보기</h2><div class="strip">'
    for i in STRIP: s += f'<a href="bestiary.html#w-{i}"><img src="images/monsters/{i.replace("-", "_")}.jpg" alt="" loading="lazy" width="320" height="320"><b>{H(names[i])}</b></a>'
    s += '</div></section>\n<div class="duo"><section class="hsec about"><h2>게임 소개</h2>'
    s += ('<p><b>몬스터헌터G(Wii ver)</b>는 캡콤이 2005년 1월 20일 한국・일본에 PS2 타이틀로 동시 발매<br>PSP 몬스터 헌터 포터블 세컨드 G의 시스템을 계승하여<br>2009년 4월 Nintendo Wii 이식한 타이틀 입니다.<br>여러가지 ' + CONV_BTN + '이 추가되어 쾌적한 플레이를 할 수 있습니다.</p>' + CONV + '</section>\n')
    s += '<section class="hsec"><h2>바로 찾기</h2><ul class="quick">' + "".join(f'<li><a href="{u}">{t}</a></li>' for u, t in QUICK) + '</ul></section></div>\n'
    s += f'''<section class="pband"><img src="images/patch/village_menu.webp" alt="한글로 번역된 마을 메뉴 화면" loading="lazy" width="800" height="442"><div><h2>한글 패치</h2><p>대사, 메뉴, 퀘스트, 그림까지 한글로 바꾼 Wii판 패치입니다.</p>
<p class="pb"><a class="main" href="{ZIP}">한글 패치 받기</a><a href="patch.html">적용 방법 보기</a></p></div></section>
'''
    write("index.html", s + foot('<script src="assets/home.js?v=' + VER + '"></script>\n'))
