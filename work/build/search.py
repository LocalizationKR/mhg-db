"""홈 통합 검색 자료: 만들어진 페이지에서 이름과 주소를 모아 assets/search-data.js 로 (모든 페이지를 만든 뒤 실행)"""
import html, re
from common import *

def _t(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
def _page(n):
    with open(os.path.join(OUT, n), encoding="utf-8") as f: return f.read()
def _name(s):
    m = re.search(r'<span class="ja[^"]*">(.*?)</span>', s)
    return _t(s.replace(m.group(0), "") if m else s), _t(m.group(1)) if m else ""

def build():
    out, n = [], {}
    def add(kind, name, ja, url, sub="", ico=""):
        out.append([kind, name, ja, url, sub, ico]); n[kind] = n.get(kind, 0) + 1
    ja = {S(m, "id"): S(m, "japanese") for m in load("monsters")}
    for i, img, nm, mt in re.findall(r'data-w="([^"]+)"><img src="([^"]+)"[^>]*><span class="nm">(.*?)</span><span class="mt">(.*?)</span>', _page("bestiary.html")):
        add("몬스터", _t(nm), ja.get(i, ""), "bestiary.html#w-" + i, _t(mt), img)
    for i, nm, qm in re.findall(r'<details class="q" id="([^"]+)"><summary>.*?<span class="qt">(.*?)</span>\s*<span class="qm">(.*?)</span></summary>', _page("quests.html")):
        add("퀘스트", _t(nm), "", "quests.html#" + i, _t(qm))
    seen = set()
    for i, ic, nm in re.findall(r'data-w="(\d+)"[^>]*><i class="ico ([^"]+)"></i><span class="nm">(.*?)</span>', _page("weapons.html")):
        if i not in seen: seen.add(i); add("무기", _t(nm), "", "weapons.html#w-" + i, "", ic)
    for c, cn in (("b", "검사"), ("g", "거너")):
        for r in range(1, 8):
            f = f"armor-{c}-r{r}.html"
            for i, ic, nm in re.findall(r'id="(set-\d+)"><h2><i class="ico ([^"]+?)(?: big)?"></i>(.*?)<span class="meta">', _page(f)):
                add("방어구", _t(nm), "", f + "#" + i, f"{cn} 레어 {r}", ic)
    for i, ic, nm, j, r in re.findall(r'data-w="(\d+)"><i class="ico ([^"]+)"></i><span class="sk-t"><span class="nm">(.*?)</span><span class="ja sk-ja">(.*?)</span><span class="sk-r">(.*?)</span>', _page("armor-skills.html")):
        add("스킬", _t(nm), _t(j), "armor-skills.html#w-" + i, _t(r), ic)
    for i, ic, b in re.findall(r'<tr id="(item-\d+)"><td><i class="ico ([^"]+)"></i><b>(.*?)</b>', _page("items.html")):
        k, j = _name(b); add("아이템", k, j, "items.html#" + i, "", ic)
    write("assets/search-data.js", "window.SRCH=" + Js(out).replace("], [", "],\n[") + ";\n")
    print("search:", n)
    return n
