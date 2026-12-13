"""홈"""
from common import *

CARDS = [
    ("weapons.html", Ico("white", "great-sword"), "무기", "7종 무기의 강화 트리 (생산 → 최종 강화), 눌러서 성능・소재 확인"),
    ("armor.html", Ico("white", "torso"), "방어구", "검사・거너 레어별 세트, 방어력・내성・스킬 합계"),
    ("armor-skills.html", Ico("cyan", "gem"), "스킬", "스킬 계통별 발동 포인트와 실제 효과"),
    ("items.html", Ico("green", "jar"), "아이템", "게임 속 설명, 매매 가격, 실제 효과와 입수 방법"),
    ("bestiary.html", Ico("white", "creature"), "몬스터", "종족별로 그림을 눌러 생태・약점・육질・갈무리 확인"),
    ("quests.html", Ico("white", "book"), "퀘스트", "마을・집회소・훈련소・이벤트 퀘스트의 목표와 보수"),
    ("maps.html", Ico("yellow", "map"), "지역 채집", "지도 아이콘을 눌러 등급별 채집 아이템 확인, 아이템 검색"),
    ("meals.html", Ico("orange", "meat"), "식사", "숙소 등급별 식재료와 조합 효과"),
    ("patch.html", Ico("green", "tools"), "한글 패치", "게임 한글 패치 받기, 적용 방법, 번역 범위"),
]

STYLE = """<style>
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 10px; margin: 16px 0; }
a.cardlink { display: block; background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 12px 16px; color: var(--ink); text-decoration: none; }
a.cardlink:hover { border-color: var(--acc); }
a.cardlink b { display: flex; align-items: center; gap: 10px; font-size: 24px; line-height: 1.3; color: var(--acc); margin-bottom: 6px; }
a.cardlink b .ico { width: 40px; height: 40px; margin: 0; flex: 0 0 auto; }
a.cardlink span { color: var(--sub); }
</style>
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
.convin h3 { margin: 0 0 8px; color: var(--acc); } .convin ul { padding-left: 20px; margin: 6px 0; }
.convx { position: absolute; top: 10px; right: 12px; background: none; border: 1px solid var(--line); color: var(--ink); border-radius: 6px; cursor: pointer; padding: 2px 8px; }
.convsrc { color: var(--sub); font-size: 12px; margin: 8px 0 0; }
</style>
"""

def build():
    s = head("index.html", SITE, extra_head=STYLE + CONV_CSS).replace(f"<h1>{SITE}</h1>", f'<h1 class="timg"><img class="mhl big" src="images/mhg_logo.png" alt="" aria-hidden="true">{SITE}</h1>', 1)
    s += ('<div class="intro"><p><b>몬스터헌터G(Wii ver)</b>는 캡콤이 2005년 1월 20일 한국・일본에 PS2 타이틀로 동시 발매<br>PSP 몬스터 헌터 포터블 세컨드 G의 시스템을 계승하여<br>2009년 4월 Nintendo Wii 이식한 타이틀 입니다.<br>여러가지 ' + CONV_BTN + '이 추가되어 쾌적한 플레이를 할 수 있습니다.</p>'
          '<p>*이 게임을 즐기는 분들의 플레이에 도움을 드리기 위한 한국어 Wiki 사이트입니다.</p></div>\n' + CONV + '<div class="cards">')
    for href, ico, t, d in CARDS: s += f'<a class="cardlink" href="{href}"><b>{ico}{t}</b><span>{d}</span></a>\n'
    s += "</div>\n"
    write("index.html", s + foot())

