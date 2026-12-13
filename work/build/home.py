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

def build():
    s = head("index.html", SITE, extra_head=STYLE).replace(f"<h1>{SITE}</h1>", f'<h1 class="timg"><img class="mhl big" src="images/mhg_logo.png" alt="" aria-hidden="true">{SITE}</h1>', 1)
    s += ('<div class="intro"><p><b>몬스터헌터G(Wii ver)</b>는 캡콤이 2005년 1월 20일 한국・일본에 PS2 타이틀로 동시 발매<br>PSP 몬스터 헌터 포터블 세컨드 G의 시스템을 계승하여<br>2009년 4월 Nintendo Wii 이식한 타이틀 입니다.<br>여러가지 편의성이 추가되어 쾌적한 플레이를 할 수 있습니다.</p>'
          '<p>*이 게임을 즐기는 분들의 플레이에 도움을 드리기 위한 한국어 Wiki 사이트입니다.</p></div>\n<div class="cards">')
    for href, ico, t, d in CARDS: s += f'<a class="cardlink" href="{href}"><b>{ico}{t}</b><span>{d}</span></a>\n'
    s += "</div>\n"
    write("index.html", s + foot())
