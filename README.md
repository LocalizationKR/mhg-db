# 몬스터헌터G (Wii) 한국어 DB

https://localizationkr.github.io/mhg-db/

Wii 「몬스터헌터G」(2009) 한국어 공략 Wiki 사이트입니다. [몬스터헌터2 (DOS) DB](https://localizationkr.github.io/mh2-dos-db/)와 같은 구조・디자인입니다.

- 무기(강화 트리・표), 방어구(세트・스킬 합계), 스킬, 아이템, 몬스터, 퀘스트, 지역 채집, 식사
- 자료: [Monster Hunter Oldschool MHG Wiki](https://wiki.mholdschool.com/mhg/)
- 이름은 Wii 몬스터헌터G 한글 패치 표기를 따릅니다.

## 빌드

`guide/` 가 그대로 GitHub Pages 로 배포됩니다(.github/workflows/pages.yml). 페이지는 로컬에서 만듭니다.

```
python3 work/build/build.py
```

필요한 입력(저장소에 없음): `work/input/json/`(위키 JSON 8개), `work/input/mhg_trans/`(한글 패치 번역표), `work/input/mh2_dict.tsv`, `work/input/weapon_tree.json` 등.
`work/build/terms_mhg.tsv`(용어 보충)와 `prose_ko.tsv`(영어 설명 번역)는 이 공략용으로 새로 쓴 것입니다.

게임 이름・용어의 권리는 CAPCOM 에 있습니다. 비영리 팬 공략입니다.
