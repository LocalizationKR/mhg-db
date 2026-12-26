"""한글 패치 안내 (릴리스: github.com/LocalizationKR/mhg-db/releases)"""
from common import *

REL = "https://github.com/LocalizationKR/mhg-db/releases/latest"
ZIP = "https://github.com/LocalizationKR/mhg-db/releases/latest/download/MHG_Wii_Korean_Patch.zip"
# PC 실행기는 따로 낸 릴리즈(pc-v*). "latest"로 표시하지 말 것: 위 ZIP 링크가 latest의 패치 zip을 받는다.
PC_TAG = "pc-v1.1"
PC_REL = f"https://github.com/LocalizationKR/mhg-db/releases/tag/{PC_TAG}"
PC_ZIP = f"https://github.com/LocalizationKR/mhg-db/releases/download/{PC_TAG}/MHG_KR_PC.zip"

STYLE = """<style>
.pbtns { display:flex; flex-wrap:wrap; gap:10px; margin:14px 0 18px; }
.pbtns a { display:inline-flex; align-items:center; gap:8px; padding:10px 18px; border-radius:8px; border:1px solid var(--line); background:var(--card); color:var(--ink); text-decoration:none; font-weight:700; }
.pbtns a.main { background:var(--acc); border-color:var(--acc); color:var(--card); }
.pshot { display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:10px; margin:10px 0; }
.pshot figure { margin:0; } .pshot img, .pimg { width:100%; max-width:640px; margin:8px auto; border-radius:6px; border:1px solid var(--line); display:block; }
.pshot figcaption { color:var(--sub); font-size:13px; margin-top:4px; text-align:center; }
.bar { display:inline-block; width:160px; height:10px; border-radius:5px; background:var(--line); vertical-align:middle; margin-right:8px; overflow:hidden; }
.bar i { display:block; height:100%; background:var(--acc); }
.card.pc { padding:12px 16px; } .card.pc ol, .card.pc ul { margin:6px 0; padding-left:22px; line-height:1.8; }
</style>
"""

def bar(pct): return f'<span class="bar"><i style="width:{pct}%"></i></span>{pct}%'

def build():
    s = head("patch.html", "한글 패치", "몬스터헌터G (Wii 일본판 ROMJ08) 비공식 한글 패치입니다.<br>게임 파일은 들어 있지 않으며, 가지고 있는 원본 디스크 이미지에 패치를 적용해 사용합니다.", False, extra_head=STYLE)
    s += f'<div class="pbtns"><a class="main" href="{ZIP}">한글 패치 받기 (최신판 zip)</a><a class="main" href="#pc">PC 실행기 (Windows)</a><a href="{REL}" target="_blank" rel="noopener">릴리스 노트・이전 버전</a></div>\n'
    s += '<div class="pshot"><figure><img src="images/patch/title.webp" alt="한글 타이틀 화면" loading="lazy"><figcaption>타이틀 화면</figcaption></figure>'
    s += '<figure><img src="images/patch/village_menu.webp" alt="마을 메뉴" loading="lazy"><figcaption>마을 메뉴</figcaption></figure>'
    s += '<figure><img src="images/patch/bestiary.webp" alt="몬스터 토벌 기록" loading="lazy"><figcaption>몬스터 토벌 기록</figcaption></figure></div>\n'

    s += '<section class="grp card pc"><h2>2026-12-15 판: 몬스터 행동 버그 수정</h2><p>이전 판(2026-12-14b까지)은 한글 글자를 넣는 과정에서 게임 프로그램(main.dol)의 숫자 데이터 98곳을 잘못 덮어써, <b>푸르푸르가 동굴에서 착지하지 않거나 가노토토스가 음폭탄에 반응하지 않는</b> 등 몬스터 행동이 원래와 달라질 수 있었습니다. 이번 판에서 이 데이터를 원본 그대로 되돌렸습니다 (번역 내용은 같음). 제보해 주신 분께 감사드립니다.</p><p class="note"><b>이전 판을 쓰시던 분은 최신 zip으로 한글판을 다시 만들어 주세요.</b> 세이브 데이터는 그대로 쓸 수 있습니다. 일반판・온라인판・Wii U 모두 해당됩니다.</p></section>\n'
    s += '<section class="grp card pc"><h2>번역 범위</h2>' + Table("ft", "항목", "분량", "진행률")
    s += Tr("게임 안 문자열", "14,983개 <span class=\"meta\">(원래 영문인 메뉴・기호・숫자 서식 100개 제외)</span>", bar(100))
    s += Tr("고정 길이 표", "96개 <span class=\"meta\">(오늘의 식재료 75종, 장비 비교창 서식, 조합서 등)</span>", bar(100))
    s += Tr("그림", "8장 <span class=\"meta\">(타이틀 로고, 경고 화면, 세이브 배너, Wii 메뉴 배너・아이콘 등)</span>", bar(100))
    s += Tr("온라인 이벤트 퀘스트", "457개 <span class=\"meta\">(온라인판: 서버에서 받는 퀘스트 이름・의뢰문)</span>", bar(100))
    s += TEND + "</section>\n"

    s += '<section class="grp card pc"><h2>적용 방법 (Windows)</h2><ol>'
    s += '<li>받은 zip을 풀고, 원본 게임 파일(RVZ / ISO / WBFS / WIA)을 <b>한글패치_적용.bat</b> 위에 끌어다 놓습니다.</li>'
    s += '<li><b>판</b>을 고릅니다: 1 일반판 / 2 온라인판(사설 서버용, 현재 접속 불가)</li>'
    s += '<li><b>형식</b>을 고릅니다: 1 RVZ(돌핀, 권장) / 2 ISO(실기 USB 로더・돌핀) / 3 WBFS(Wii 실기 USB 로더) / 4 Wii U(vWii USB 로더・인젝트)</li>'
    s += '<li><b>결과물</b> 폴더에 한글판이 만들어집니다 (2~5분).</li></ol>'
    s += '<img class="pimg" src="images/patch/how_to_patch.webp" alt="한글패치 사용 방법" loading="lazy">'
    s += '<p class="note"><b>Wii U</b>: 형식 4를 고르면 Wii U용 WBFS와 「Wii U 안내.txt」가 만들어집니다. vWii의 USB 로더(USB Loader GX + vWii용 d2x cIOS)로 실행하거나, WiiVC 인젝터로 Wii U 메뉴에 넣어 게임패드로 할 수 있습니다. 인젝터용 Wii U 키・베이스 게임은 들어 있지 않습니다.</p>'
    s += '<p class="note">실기(Wii, Wii U vWii)에서 쓰시는 분은 2026-12-14 판 이후의 bat으로 ISO・WBFS를 다시 만들어 주세요. 이전 판으로 만든 ISO・WBFS는 실기에서 멈출 수 있습니다.</p>'
    s += f'<p class="note">Mac・Linux・Steam Deck 은 디스크 안 파일 3개에 직접 xdelta 패치를 거는 방법을 씁니다. 자세한 순서는 <a href="{REL}" target="_blank" rel="noopener">릴리스 노트</a>와 zip 안의 읽어주세요.txt 를 보세요.</p></section>\n'

    s += '<section class="grp card pc" id="pc"><h2>PC 실행기 (Windows 10/11)</h2>'
    s += '<p>돌핀 에뮬레이터가 들어 있어, 가지고 있는 게임 파일의 위치만 정하면 바로 한글로 실행됩니다. <b>게임 파일은 들어 있지 않습니다.</b></p>'
    s += f'<div class="pbtns"><a class="main" href="{PC_ZIP}">PC 실행기 받기 (zip, 44MB)</a><a href="{PC_REL}" target="_blank" rel="noopener">설명・이전 버전</a></div>'
    s += '<ol><li>받은 zip을 원하는 폴더에 풀고 <b>MHG.exe</b>를 실행합니다.</li>'
    s += '<li>직접 가지고 있는 원본 게임 파일(RVZ / ISO / WBFS / WIA)의 <b>위치</b>를 고릅니다. 원본은 그 자리에 두고 읽기만 합니다.</li>'
    s += '<li>한글 패치를 자동으로 받아 적용합니다. 진행률이 100%가 되면 <b>게임 시작</b>을 누릅니다.</li></ol>'
    s += '<div style="display:flex;flex-wrap:wrap;gap:12px;justify-content:center;align-items:center"><figure style="margin:0;flex:0 1 300px"><img class="pimg" src="images/patch/pc_launcher.webp" alt="PC 실행기 화면" loading="lazy"><figcaption style="text-align:center">PC 실행기</figcaption></figure><figure style="margin:0;flex:1 1 320px;max-width:560px"><img class="pimg" src="images/patch/online_single.webp" alt="온라인 싱글 모드 공지 화면" loading="lazy"><figcaption style="text-align:center">온라인 싱글 접속 화면</figcaption></figure></div>'
    s += '<ul><li><b>기본</b>: 마을・훈련소</li><li><b>온라인 싱글</b>: 내 PC 안에서만 도는 서버로 온라인 집회소와 이벤트 퀘스트를 혼자 합니다. 집회소・이벤트 몬스터의 체력은 원래의 1/4입니다. <b style="color:#e5484d">온라인 싱글에서는 터보(배속) 모드를 쓰지 마세요. 게임이 튕깁니다.</b> Tab 키를 누르고 있으면 배속이 됩니다.</li></ul>'
    s += '<p class="note">처음 준비할 때 인터넷 연결과 빈 공간 4GB가 필요합니다. 코드 서명이 없어 Windows가 처음 실행 때 경고를 보일 수 있습니다. 연결을 마친 실행기 폴더에는 게임에서 꺼낸 파일이 있으니 폴더째 공유하지 마십시오.</p></section>\n'

    s += '<section class="grp card pc"><h2>온라인 (사설 서버)</h2><p><b>현재 서버가 닫혀 접속할 수 없습니다.</b> 지금은 일반판을 골라 주세요. 아래는 서버가 열려 있을 때의 접속 방법입니다.</p><ul>'
    s += '<li>온라인판을 돌핀에서 그대로 실행하면 됩니다 (Riivolution 필요 없음).</li>'
    s += '<li>DNS 자동 → 「도시로」 → Brave 서버.</li>'
    s += '<li><b style="color:#e5484d">에뮬 사용시 터보,배속 모드 쓰면 튕길 수 있으니 지양해주세요. 치트키도 마찬가지 입니다.</b></li></ul></section>\n'

    s += '<section class="grp card pc"><h2>자료와 라이선스</h2><ul>'
    s += '<li>한글 폰트: 한글날팀 PSP용 한글 폰트(몬스터헌터 포터블 2nd G 한글 패치) 기반. 일부 작은 글자는 갈무리(Galmuri, SIL OFL 1.1)</li>'
    s += '<li>타이틀 로고 한글: a유토피아</li>'
    s += '<li>용어: 한글날팀 MHP2G 번역, 몬스터 이름은 나무위키 표기</li>'
    s += '<li>동봉 도구: DolphinTool (GPL-2.0+), xdelta3 (GPL-2.0), Wiimms ISO Tools (GPL-2.0)</li>'
    s += '<li>PC 실행기 동봉: Dolphin 2609b (GPL-2.0+), xdelta3 (GPL-2.0), MH3SP 수정판 (AGPL-3.0), Python (PSF)</li>'
    s += '<li>게임 이미지 파일은 공유하지 마십시오. Monster Hunter는 CAPCOM의 상표이며, 이 패치는 CAPCOM과 관련 없는 비공식 팬 번역입니다.</li></ul></section>\n'
    write("patch.html", s + foot())
