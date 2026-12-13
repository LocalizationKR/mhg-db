"""장비 시뮬레이터 (MH2 DB simulator.html 을 MHG 에 맞춤: 슬롯・장식주 없음, 내성 4개, 동계통＋)"""
import html as _h, os, re, time
from common import *
import armor as A

def text(s): return _h.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()

def build(allp):
    tree = {S(t, "japanese"): t for t in load("armor_skills")}
    sk_idx, sk_list = {}, []
    def sk(j):
        if j not in sk_idx: sk_idx[j] = len(sk_list); sk_list.append(j)
        return sk_idx[j]
    rows = []
    for p in allp:
        a = p.a
        if any(MatJ(m) == "訓練所専用" for m in a.get("mats", [])): continue  # 훈련소 전용은 실제 장비로 못 씀
        lb, lg = A.LINKC[0].get(p.id, ""), A.LINKC[1].get(p.id, "")
        if not lb and not lg: continue
        cls = 0 if p.cls == "Blademaster" else 1 if p.cls == "Gunner" else 2
        sex = 1 if p.sex == "Male" else 2 if p.sex == "Female" else 0
        tu = tp = 0; pts = []
        for x in a.get("skills", []):
            j = S(x, "j")
            if j in A.TORSO_UP: tu = 1; continue
            if j in A.TORSO_PLUS: tp = A.TORSO_PLUS[j]; continue
            if j: pts.append([sk(j), A.pt(S(x, "q"))])
        d = int(a.get("def") or 0)
        res = [int(x) for x in (a.get("res") or [0, 0, 0, 0])[:4]]
        rows.append([p.part, Tk(p.name), p.rar, cls, sex, d, d, 0, res, pts, tu, lb, lg, p.name, tp])
    sl = []
    for j in sk_list:
        t = tree.get(j)
        st = []
        if t:
            for x in t.get("stages", []):
                v = A.pt(x.get("points"))
                if v: st.append([v, Tk(S(x, "j")), EffD(S(x, "d")), S(x, "j")])
        sl.append([Tk(j), st, text(P(S(t, "desc"))) if t and S(t, "desc") else "", A.sk_cat(S(t, "id")) if t else 2, j])
    v = time.strftime("%Y%m%d%H%M")
    with open(os.path.join(OUT, "assets", "sim-data.js"), "w", encoding="utf-8") as f:
        f.write("window.SIMD=" + Js({"a": rows, "d": [], "s": sl}) + ";\n")
    s = head("simulator.html", "방어구 조합 검색", "원하는 스킬을 선택하면 방어구 5부위를 조합해 해당 스킬이 모두 발동하는 장비 구성을 찾아줍니다.<br>MHG에는 슬롯과 장식주가 없으므로 방어구 자체의 스킬 포인트만으로 계산합니다.<br>※ 훈련소 전용 장비는 검색 대상에서 제외됩니다.", extra_head=STYLE)
    s = s.replace("<h1>방어구 조합 검색</h1>", "<h1>방어구 조합 검색<span class=\"alpha\">알파 버전</span></h1>")
    s += BODY + '<p class="note">방어구 수치는 이 사이트의 방어구 페이지와 같은 자료입니다. 동계통배가는 부위마다 몸통 방어구 포인트를 한 번 더 더하고, 동계통＋1/＋2 는 몸통 방어구에 있는 모든 스킬 포인트에 1/2를 더합니다. 알파 버전이라 결과가 틀릴 수 있습니다.</p>'
    scripts = "".join(f'<script src="assets/{n}?v={v}"></script>\n' for n in ("sim-data.js", "sim-core.js", "sim.js"))
    write("simulator.html", s + foot(scripts))
    # 워커의 캐시 버전도 맞춘다
    wp = os.path.join(OUT, "assets", "sim-worker.js"); w = open(wp, encoding="utf-8").read()
    open(wp, "w", encoding="utf-8").write(re.sub(r"\?v=\d+", "?v=" + v, w))
    sp = os.path.join(OUT, "assets", "sim.js"); w = open(sp, encoding="utf-8").read()
    open(sp, "w", encoding="utf-8").write(re.sub(r"sim-worker\.js\?v=\d+", "sim-worker.js?v=" + v, w))
    print("sim:", len(rows), "armor,", len(sl), "skills")

BODY = '''
<div class="sim-box">
  <h2>1. 원하는 스킬</h2>
  <div class="vtabs" id="skcat"></div>
  <input id="skq" type="search" placeholder="스킬 찾기 (예: 공격, 귀마개, 체력)" title="모든 분류에서 찾습니다" autocomplete="off"> <span id="skqn" class="note"></span>
  <div id="sklist"></div>
  <div class="sim-row"><span class="lab">고른 스킬</span></div><div class="sim-row"><div id="chips"></div></div>
  <div class="resetrow"><button type="button" id="reset" class="resetbtn">[ 초기화 ]</button></div>
</div>

<div class="sim-box">
  <h2>2. 조건</h2>
  <div class="sim-row"><span class="lab">직업</span><label><input type="radio" name="cls" value="0" checked>검사</label><label><input type="radio" name="cls" value="1">거너</label></div>
  <div class="sim-row"><span class="lab">성별</span><label><input type="radio" name="sex" value="1" checked>남</label><label><input type="radio" name="sex" value="2">여</label></div>
  <div class="sim-row"><span class="lab">방어구 레어</span><select id="rar"></select><span class="note">이하만 사용 (진행도에 맞춰 낮추세요)</span></div>
  <div class="sim-row"><span class="lab">기타</span><label><input type="checkbox" id="noneg">마이너스 스킬이 발동하는 조합 빼기</label></div>
  <div class="sim-row"><span class="lab">정렬</span><select id="sort"><option value="def">방어력 높은 순</option><option value="rar">레어 낮은 순</option><option value="extra">추가 발동 스킬 많은 순</option></select></div>
  <div class="sim-row"><button id="go" type="button" disabled>검색</button><span id="stat"></span></div>
</div>

<div id="out"></div>
'''

STYLE = open(os.path.join(HERE, "sim_style.css"), encoding="utf-8").read() if os.path.exists(os.path.join(HERE, "sim_style.css")) else ""
