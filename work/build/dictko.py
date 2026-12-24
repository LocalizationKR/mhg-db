"""한글 패치 번역표(ja→ko) 사전. MHG 패치(1순위) → 공략 수동표 → MH2 패치(보조) 순서로 먼저 들어간 것이 우선."""
import glob, os, re, unicodedata

MAP = {}
SRC = {}

def key(s):
    if s is None: return ""
    s = s.replace("\\n", "").replace("\n", "")
    s = re.sub(r"~C\d\d", "", s)
    s = re.sub(r"(?s)<sub>.*?</sub>", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("黑", "黒")
    s = re.sub(r"\s+", "", s)
    return s

def clean(ko):
    ko = re.sub(r"~C\d\d", "", ko)
    ko = ko.replace("\\n", " ").replace("\n", " ")
    ko = re.sub(r"(?<=[가-힣])　+(?=[가-힣])", "", ko)
    ko = re.sub(r" {2,}", " ", ko).strip()
    return ko

KANA = re.compile(r"[ぁ-ゖァ-ヺ]")

def put(ja, ko, src):
    k = key(ja)
    if not k or not ko or KANA.search(ko): return
    if k not in MAP:
        MAP[k] = clean(ko); SRC[k] = src

def put_pair(ja, ko, src):
    put(ja, ko, src)
    if ja.startswith("≪") and ko.startswith("≪"):
        a, b = ja.find("≫"), ko.find("≫")
        if a > 0 and b > 0:
            put(ja[:a+1], ko[:b+1], src); put(ja[a+1:], ko[b+1:], src)
    m = re.match(r"^(.*?)(\\n)?(~C\d\d)?（[^）]*）\s*$", ja, re.S)
    m2 = re.match(r"^(.*?)(\\n)?(~C\d\d)?\s*\([^)]*\)\s*$", ko, re.S)
    if m and m2: put(m.group(1), m2.group(1), src)

def read_tsv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return [l.rstrip("\r\n").split("\t") for l in f]

def load_pairs(path, src):
    """ja<TAB>ko 또는 addr<TAB>ja<TAB>ko"""
    for p in read_tsv(path):
        if len(p) < 2: continue
        if len(p) >= 3 and re.fullmatch(r"[0-9A-Fa-f]{5,8}", p[0]): ja, ko = p[1], p[2]
        else: ja, ko = p[0], p[1]
        if ja == "ja": continue
        put_pair(ja, ko, src)

def unesc(t):
    out=[]; i=0
    while i < len(t):
        c=t[i]
        if c=='\\' and i+1 < len(t):
            out.append({'n':'\n','r':'\r','t':'\t','\\':'\\'}.get(t[i+1],'\\'+t[i+1])); i+=2
        else: out.append(c); i+=1
    return ''.join(out)

def load_mhg(trans, mh2_dict_tsv):
    """한글 패치 build_all.load_trans 와 같은 우선순위: kn_*.tsv(패치 번역) > ko_*.tsv > mh2_dict(패치 기본 사전)."""
    srcs = {}
    for p in sorted(glob.glob(os.path.join(trans, "kn_*.tsv")), reverse=True):  # 뒤 파일이 이기므로 역순으로 먼저 넣음
        grp = os.path.basename(p).split("_")[1]
        if grp not in srcs:
            srcs[grp] = {r[0]: unesc(r[2]) for r in read_tsv(os.path.join(trans, f"src_{grp}.tsv"))[1:] if len(r) >= 3}
        for r in read_tsv(p)[1:]:
            if len(r) >= 2 and r[1] and r[0] in srcs[grp]:
                put_pair(srcs[grp][r[0]], unesc(r[1]), "mhg")
    for p in sorted(glob.glob(os.path.join(trans, "fixed_dol.tsv"))):
        for r in read_tsv(p):
            if len(r) >= 4 and not r[0].startswith("#"): put_pair(r[2], r[3], "mhg")
    for p in sorted(glob.glob(os.path.join(trans, "ko_*.tsv")), reverse=True):
        for r in read_tsv(p)[1:]:
            if len(r) >= 2: put_pair(unesc(r[0]), unesc(r[1]), "mhg")
    if mh2_dict_tsv and os.path.exists(mh2_dict_tsv):
        for r in read_tsv(mh2_dict_tsv)[1:]:
            if len(r) >= 2: put_pair(unesc(r[0]), unesc(r[1]), "mhg-base")

def load_terms_md(path):
    """MHG 패치 용어 메모(terms_ko.md): 표 | ja | ko | 와 「ja=ko, ja=ko」 목록"""
    if not os.path.exists(path): return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line.startswith("|"):
            c = [x.strip() for x in line.strip("|").split("|")]
            if len(c) >= 2 and c[0] not in ("일본어", "---") and not c[0].startswith("-"):
                ja = [x.strip() for x in c[0].split("/")]; ko = [x.strip() for x in c[1].split("/")]
                if len(ja) == len(ko):
                    for a, b in zip(ja, ko): put(a, b, "mhg")
        elif line.startswith("- "):
            for part in re.split(r",\s*", re.sub(r"\(.*?\)", "", line[2:])):
                if "=" in part:
                    a, b = part.split("=", 1)
                    if "○" not in a: put(a.strip(), b.strip(), "mhg")

MH2_ORDER = ['ov0_items_names','ov0_equip_names','equip_new_terms','items_new_terms','ov0_titles','ov0_areas','ov0_misc','ov0_misc6',
  'ov0_ui1','ov0_ui2','ov0_ui3','ov0_ui4','ov0_ui5','ov0_items_desc1','ov0_items_desc2','ov0_items_desc3','ov0_items_desc4',
  'ov0_items_desc5','ov0_items_desc6','ov0_items_desc_pots','ov0_ecology','ov0_deco_gen','ov0_missed','ov0_equip_desc1',
  'ov0_equip_desc2','ov0_equip_desc3','ov0_equip_desc4','ov0_equip_desc5','ov0_equip_desc6','ov0_equip_desc7','ov0_equip_desc8',
  'ov1_select','ov9_expanded','ov9_dict1','ov9_dict2','ov9_dict3','ov9_dict4','ov3_npcnames','ov8_net','dict_ov3_b14']

def load_all(mhg_trans, mh2_dict_tsv, manual_tsvs, mh2_trans):
    """manual(공략 전용, 패치에 없는 말만) → MHG 패치 → MH2 패치 TSV(보조)"""
    MAP.clear(); SRC.clear()
    load_terms_md(os.path.join(mhg_trans, "terms_ko.md"))
    load_mhg(mhg_trans, mh2_dict_tsv)
    for m in manual_tsvs:
        if os.path.exists(m): load_pairs(m, "manual")
    for n in MH2_ORDER:
        p = os.path.join(mh2_trans, n + ".tsv")
        if os.path.exists(p): load_pairs(p, "mh2")
    for k, v in MAP.items():  # 한국에서 부르는 이름으로 통일 (12-24 사용자)
        if "파미통" in v: MAP[k] = v.replace("파미통", "패미통")

def get(ja):
    return MAP.get(key(ja))
