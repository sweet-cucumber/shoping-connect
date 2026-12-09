# -*- coding: utf-8 -*-
"""data/click_scan_latest.json → data/products.json 의 clicks 갱신.

scan_clicks.py 는 abacus 의 상품별 누적 클릭수를 읽어 오기만 한다.
이 스크립트가 그 값을 products.json 에 반영하면 build.py 가 상품관·홈을 다시 굽고,
워크플로우가 변경분을 자동 커밋한다.

- 파일에 없는(이번에 못 읽은) 상품은 건드리지 않는다.
- 클릭이 0인 상품은 키를 지워 products.json 이 불필요하게 커지지 않게 한다.
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
PRODUCTS = os.path.join(BASE, "products.json")
SCAN = os.path.join(BASE, "click_scan_latest.json")


def main():
    try:
        with open(SCAN, encoding="utf-8") as f:
            scan = json.load(f)
    except Exception as e:
        print("[skip] click_scan_latest.json 없음:", e, file=sys.stderr)
        return 0

    counts = scan.get("counts") or {}
    if not counts:
        print("[skip] 스캔 결과가 비어 있음", file=sys.stderr)
        return 0

    with open(PRODUCTS, encoding="utf-8") as f:
        rows = json.load(f)

    changed = 0
    covered = 0
    for row in rows:
        i = str(row.get("i"))
        if i not in counts:
            continue
        covered += 1
        new = int(counts[i].get("clicks") or 0)
        old = int(row.get("clicks") or 0)
        if new == old:
            continue
        changed += 1
        if new <= 0:
            row.pop("clicks", None)
        else:
            row["clicks"] = new

    if changed:
        tmp = PRODUCTS + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)
        os.replace(tmp, PRODUCTS)

    total_clicks = sum(int(r.get("clicks") or 0) for r in rows)
    print(f"clicks applied: {changed} changed / {covered} covered / {len(rows)} products"
          f" · total clicks {total_clicks} · scanned_at {scan.get('scanned_at')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
