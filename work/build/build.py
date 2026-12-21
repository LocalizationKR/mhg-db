"""MHG 위키 JSON(work/input/json) + 한글 패치 번역표 → guide/*.html
사용: python work/build/build.py"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import common as C
import search, patch, weapons, armor, sim, items, bestiary, quests, maps, meals, home

def main():
    C.init_dict(); C.build_links(); quests.init_links()
    weapons.build()
    alink, allp, sets = armor.build()
    armor.skills(alink, allp)
    sim.build(allp)
    items.build()
    bestiary.build()
    quests.build()
    maps.build()
    meals.build()
    patch.build(); home.build(search.build())
    print("pages done; dict misses", len(C.MISS), "prose misses", len(C.MISS_PROSE))
    with open(os.path.join(C.HERE, "..", "input", "misses.tsv"), "w", encoding="utf-8") as f:
        for k, v in sorted(C.MISS.items(), key=lambda x: x[1]): f.write(v + "\t" + k.replace("\n", "\\n") + "\n")
    with open(os.path.join(C.HERE, "..", "input", "prose_missing.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(sorted(C.MISS_PROSE)))

if __name__ == "__main__": main()
