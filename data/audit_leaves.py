# -*- coding: utf-8 -*-
"""처방전 오매칭 전수 검수 — 네트워크 없이 data/products.json + pain_taxonomy.py 만으로
세부 처방 87개를 다시 매칭해, 각 처방에 어떤 상품이 들어갔는지 전부 찍는다.

usage:
  python3 data/audit_leaves.py            # 전체 목록
  python3 data/audit_leaves.py car        # 특정 1단계만
  python3 data/audit_leaves.py --suspect  # 의심 상품만(다른 결핍 맥락 낱말) 보기
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pain_taxonomy import TAXONOMY            # noqa: E402
from painpoint_radar import match_leaf, load_products  # noqa: E402

# 1단계 맥락을 벗어나면 바로 눈에 띄는 낱말들 — 검수용 휴리스틱(자동 삭제 아님)
OFF_DOMAIN = {
    "food": ["고양이", "모래", "강아지", "사료", "간식1", "베개", "팬트리", "수납", "면도", "가습",
             "세제", "토퍼", "매트리스", "비데", "키링", "인형"],
    "car": ["고양이", "모래", "김치", "약과", "초콜릿", "프라이팬", "유리잔", "술잔", "인형", "키링",
            "가습", "텀블러", "패치", "쿠션", "화장품", "크림", "간식", "사료", "방석"],
    "clean": ["차량", "자동차", "강아지", "사료", "간식", "고양이", "프라이팬", "텀블러", "가습",
              "토퍼", "매트리스"],
    "dry": ["쓰레기통", "온풍기", "헤어드라이", "사과", "비데", "도시락", "텀블러", "디퓨저",
            "강아지", "프라이팬"],
    "sleep": ["양말", "토퍼2", "의자", "보호대", "앰플", "미스트", "방풍비닐"],
    "messy": ["에코백", "가방", "화장품", "마사지", "코털", "트리머", "디퓨저", "차량", "화분"],
    "noise": ["스피커", "키보드", "케틀벨", "덤벨", "골전도"],
    "ache": ["온풍기", "복코", "콧볼", "데스크매트", "방석", "슬리퍼", "장화"],
    "gift": ["고양이", "모래", "사료"],
    "cold": ["무드등", "이불", "토퍼", "맨투맨", "인형", "비니", "마스크"],
}


def suspect(cat_id, title):
    return [w for w in OFF_DOMAIN.get(cat_id, []) if w in title]


def main(argv):
    only = [a for a in argv[1:] if not a.startswith("--")]
    show_suspect = "--suspect" in argv
    products = load_products()
    total = leaves = suspects = 0
    thin = []
    for cat in TAXONOMY:
        if only and cat["id"] not in only:
            continue
        print("\n### %s %s" % (cat["id"], cat["title"]))
        for g in cat["groups"]:
            used = set()
            rows = []
            for lf in g["leaves"]:
                items, widened = match_leaf(products, cat, g, lf, exclude=used)
                used.update(it["i"] for it in items)
                rows.append((lf, items, widened))
            print("  -- %s" % g["title"])
            for lf, items, widened in rows:
                if show_suspect:
                    bad = [(it["n"], suspect(cat["id"], it["n"])) for it in items]
                    bad = [b for b in bad if b[1]]
                    if not bad:
                        continue
                    print("    [%s] %s" % (lf["id"], lf["title"]))
                    for n, w in bad:
                        print("        ⚠ %s  ← %s" % (n[:88], ",".join(w)))
                    suspects += len(bad)
                    continue
                leaves += 1
                total += len(items)
                print("    [%s] %s (%d)%s" % (lf["id"], lf["title"], len(items),
                                              "  ← 보충" if widened else ""))
                if not items:
                    thin.append(lf["id"])
                for it in items:
                    flag = suspect(cat["id"], it["n"])
                    suspects += 1 if flag else 0
                    print("        %s %s" % ("⚠" if flag else "·", it["n"][:92]))
    if show_suspect:
        print("\n의심 상품 %d개" % suspects)
        return 0
    print("\n== 세부 처방 %d개 · 상품 %d개 · 평균 %.1f · 0개 처방 %s"
          % (leaves, total, (total / leaves if leaves else 0), thin or "없음"))
    print("   의심 낱말이 걸린 상품 %d개" % suspects)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
