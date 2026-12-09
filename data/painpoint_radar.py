# -*- coding: utf-8 -*-
"""생활 결핍 레이더 — '요즘 사람들이 실제로 검색하는 불편'을 3단계 트리로 펼친다.

1) 공개 신호 수집(로그인·키 없이 쓰는 엔드포인트만)
   - 네이버 자동완성  https://ac.search.naver.com/nx/ac
   - 구글 자동완성    https://suggestqueries.google.com/complete/search  (네이버 실패 시 대체)
   - 구글 트렌드 RSS  https://trends.google.com/trending/rss?geo=KR
   이 신호는 1단계 결핍의 '순서'를 정하는 데만 쓰고 화면에는 내보내지 않는다.

2) 3단계 사전(data/pain_taxonomy.py)
   1단계 큰 결핍 → 2단계 상황 → 3단계 세부 해결 방식 → 상품 최대 10개 매칭
   각 단계 키워드는 data/products.json(1,187개) 제목에서 상품을 찾는다.
   세부 단계 정확 일치를 먼저 채우고, TARGET_MIN(5)이 안 되면 같은 상황 키워드로만 보충한다.
   넓힐 때는 다른 세부 단계가 이미 맡은 키워드를 빼고, 처방마다 정한 '맥락(scope)'을 벗어난
   상품(차량 처방에 고양이모래·식품 등)은 키워드가 스쳐도 넣지 않는다.
   억지로 개수를 채우지 않는다 — 맞는 상품이 3개면 3개만 보여 준다.

결과: data/painpoints.json → build_need_finder.py 가 need-finder.html 로 굽는다.
네트워크가 전부 실패하면 live=false 로 기록하거나 기존 파일을 유지한다.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pain_taxonomy import TAXONOMY  # noqa: E402

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS = os.path.join(BASE_DIR, "products.json")
OUT = os.path.join(BASE_DIR, "painpoints.json")

KST = timezone(timedelta(hours=9))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

MAX_ITEMS = 10   # 세부 처방 하나에 보여 줄 상품 상한
TARGET_MIN = 5   # 진짜 맞는 상품이 이만큼이면 굳이 넓히지 않는다(억지로 채우지 않음)
MIN_ITEMS = 1    # 맞는 상품이 하나뿐이면 하나만 보여 준다(무관한 상품으로 채우지 않음)


# ---------------------------------------------------------------------------
# 공개 엔드포인트
# ---------------------------------------------------------------------------
def _get(url, timeout=7, tries=2):
    for attempt in range(tries):
        req = urllib.request.Request(url, headers={
            "User-Agent": UA, "Accept": "*/*",
            "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.6",
        })
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 403, 404):
                return None
            time.sleep(1.2 + attempt * 1.5)
        except Exception:
            time.sleep(1.0 + attempt * 1.5)
    return None


def naver_suggest(q):
    url = ("https://ac.search.naver.com/nx/ac?q=" + urllib.parse.quote(q) +
           "&con=1&frm=nv&ans=2&r_format=json&r_enc=UTF-8&r_unicode=0"
           "&t_koreng=1&run=2&rev=4&q_enc=UTF-8&st=100")
    raw = _get(url)
    if not raw:
        return []
    try:
        d = json.loads(raw.decode("utf-8", "replace"))
    except Exception:
        return []
    out = []
    for block in d.get("items") or []:
        for it in block:
            if isinstance(it, list) and it and isinstance(it[0], str):
                out.append(it[0])
            elif isinstance(it, str):
                out.append(it)
    return out


def google_suggest(q):
    url = ("https://suggestqueries.google.com/complete/search?client=firefox"
           "&hl=ko&gl=kr&q=" + urllib.parse.quote(q))
    raw = _get(url)
    if not raw:
        return []
    try:
        d = json.loads(raw.decode("utf-8", "replace"))
        return [s for s in d[1] if isinstance(s, str)]
    except Exception:
        return []


def google_trends_kr():
    raw = _get("https://trends.google.com/trending/rss?geo=KR", timeout=9)
    if not raw:
        return []
    text = raw.decode("utf-8", "replace")
    return [re.sub(r"<!\[CDATA\[|\]\]>", "", t).strip()
            for t in re.findall(r"<item>.*?<title>(.*?)</title>", text, re.S)]


# ---------------------------------------------------------------------------
# 점수화 (1단계 순서용, 화면에 숫자는 노출하지 않는다)
# ---------------------------------------------------------------------------
def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u200b", "")).strip().lower()


def score_category(cat, suggestions, trend_terms):
    """(점수, 실제로 모인 고민 검색어 수). 점수는 1단계 순서용, 건수는 화면에 그대로 쓴다."""
    seen, uniq = set(), []
    for s in suggestions:
        k = norm(s)
        if k and k not in seen and len(k) <= 40:
            seen.add(k)
            uniq.append(s.strip())
    intent_hits = sum(1 for s in uniq if any(w in s for w in cat["intent"]))
    score = len(uniq) * 1.0 + intent_hits * 2.2
    trend_hit = any(any(w in norm(t) for w in cat["intent"]) for t in trend_terms)
    if trend_hit:
        score += 3.0
    return round(score, 1), len(uniq)


# ---------------------------------------------------------------------------
# 상품 매칭
# ---------------------------------------------------------------------------
def rate_of(row):
    try:
        p = int(str(row.get("p", "0")).replace(",", "") or 0)
        o = int(str(row.get("o", "0")).replace(",", "") or 0)
        if o > p > 0:
            return round((1 - p / o) * 100)
    except Exception:
        pass
    return 0


def price_of(row):
    try:
        return int(str(row.get("p", "0")).replace(",", "") or 0)
    except Exception:
        return 0


TOKEN_RE = re.compile(r"[0-9A-Za-z가-힣]+")
WEAK_MAX = 1   # 세부 처방 하나에 섞을 수 있는 '한 단어만 스친' 상품 수


def pick(products, keywords, avoid, min_price=None, max_price=None, need=MAX_ITEMS,
         exclude=None, require_any=None, primary=None, brand_cap=3, combo_cap=3,
         min_hits=1, scope_any=None, must_any=None):
    """키워드 적중 → 제목 앞부분 → 할인율 → 클릭 순으로 고르되 브랜드/이유가 겹치지 않게.

    primary(세부 단계 고유 키워드)에 걸린 상품은 그 아래 단계 키워드만 걸린 상품보다
    항상 앞에 둔다. min_hits 를 올리면 서로 다른 키워드에 여러 번 걸린 상품만 남겨
    한 단어만 스친 오매칭을 걸러 낸다.
    scope_any 는 그 처방의 '본래 맥락'을 정하는 낱말 — 이 중 하나도 제목에 없으면
    키워드가 스쳐도 넣지 않는다. (예: 차량 처방에는 차량·자동차·와이퍼·유막 같은 낱말 필수)
    보충 확장 단계에서도 같은 맥락을 지켜 식품·반려용품이 섞이지 않게 한다.
    """
    scored = []
    for row in products:
        title = row.get("n") or ""
        if not title or not row.get("u") or not row.get("g"):
            continue
        if any(a in title for a in avoid):
            continue
        if scope_any and not any(w in title for w in scope_any):
            continue
        if require_any and not any(w in title for w in require_any):
            continue
        hits = [k for k in keywords if k in title]
        if len(hits) < min_hits:
            continue
        if must_any and not any(k in must_any for k in hits):
            continue  # 보충 단계에서도 세부 단계 고유 키워드에 한 번은 걸려야 한다
        # '층간소음'과 '소음'처럼 겹치는 키워드는 한 번으로 센다(한 단어만 스친 오매칭 방지)
        solid = [k for k in hits if not any(k != k2 and k in k2 for k2 in hits)]
        if len(solid) < min_hits:
            continue
        # 낱말 앞머리에 걸린 키워드(배스룸·문풍지·건조기)는 강한 일치,
        # '동결건조'의 '건조', '비누향'의 '비누'처럼 낱말 속에 박혀 걸린 키워드는 약한 일치로 본다.
        tokens = TOKEN_RE.findall(title)
        strong_hits = [k for k in hits if any(t.startswith(k) for t in tokens)]
        is_strong = bool(strong_hits)
        price = price_of(row)
        if min_price and price < min_price:
            continue
        if max_price and price > max_price:
            continue
        rate = rate_of(row)
        clicks = int(row.get("clicks") or 0)
        early = any(k in title[:26] for k in hits)
        exact = bool(primary) and any(k in primary for k in strong_hits)
        score = (len(strong_hits) * 10 + (len(hits) - len(strong_hits)) * 2
                 + (4 if early else 0) + min(rate, 60) * 0.12 + clicks * 1.5)
        blocked = bool(exclude) and row.get("i") in exclude
        if blocked:
            score -= 1000  # 같은 그룹의 다른 세부 단계가 이미 보여 준 상품은 맨 뒤로 미룬다
        scored.append((blocked, not is_strong, not exact, -score, row, hits))
    scored.sort(key=lambda x: (x[0], x[1], x[2], x[3]))

    picked, brands, hit_counts = [], {}, {}
    weak_used = 0
    for _b, weak, _e, _s, row, hits in scored:
        if weak and weak_used >= WEAK_MAX:
            continue  # 약한 일치만 있는 상품은 몇 개까지만
        brand = (row.get("s") or "").strip()
        brand = (row.get("s") or "").strip()
        if brand and brands.get(brand, 0) >= brand_cap:
            continue
        hkey = frozenset(hits)
        if hit_counts.get(hkey, 0) >= combo_cap:
            continue  # 같은 이유(키워드 조합)로 뽑힌 상품이 목록을 독차지하지 않게
        picked.append(dict(
            i=row.get("i"), n=row.get("n"), s=brand, p=row.get("p"),
            o=row.get("o") or "", rate=rate_of(row), g=row.get("g"), u=row.get("u"),
            clicks=int(row.get("clicks") or 0),
        ))
        if brand:
            brands[brand] = brands.get(brand, 0) + 1
        hit_counts[hkey] = hit_counts.get(hkey, 0) + 1
        if weak:
            weak_used += 1
        if len(picked) >= need:
            break
    return picked


def match_leaf(products, cat, group, leaf, exclude=None):
    """세부 단계 정확 일치를 먼저 채우고, TARGET_MIN 이 안 되면 같은 2단계(상황) 키워드로만 보충한다.

    넓힐 때는 다른 세부 단계가 이미 맡은 키워드를 빼서 오매칭(가짜 일치)을 막는다.
    예) '욕실 세정제' 처방에 '핸드워시' 상품이 섞이는 것은, 핸드워시가 같은 상황의
    다른 세부 단계(손 씻기) 몫이므로 보충 키워드에서 제외된다.
    1단계(큰 결핍) 키워드로까지 넓히면 다른 상황의 상품(차량 처방에 청소기·방향제)이
    섞이므로 넓히지 않는다. 진짜 맞는 상품이 적으면 적은 대로 보여 준다.
    """
    avoid = list(dict.fromkeys((cat.get("avoid") or []) + (group.get("avoid") or [])
                              + (leaf.get("avoid") or [])))
    require_any = leaf.get("require_any") or group.get("require_any") or cat.get("require_any")
    # 이 처방의 본래 맥락 — 세부 단계 → 상황 → 큰 결핍 순으로 가장 좁게 정한 것을 쓴다.
    scope_any = leaf.get("scope") or group.get("scope") or cat.get("scope")
    min_price, max_price = leaf.get("min_price"), leaf.get("max_price")

    base = leaf["kw"]
    sibling_kw = set()
    for other in group["leaves"]:
        if other is not leaf:
            sibling_kw.update(other["kw"])
    # 2단계(같은 상황) 안에서 아직 아무 세부 단계도 맡지 않은 공통 키워드만 보충에 쓴다.
    group_extra = [k for k in group["kw"] if k not in base and k not in sibling_kw]

    # 1차: 세부 단계 정확 일치 → 2차: 같은 상황 공통 키워드(2개 이상 겹칠 때만).
    stages = [
        (base, 3, 3, 1),
        (base + group_extra, 3, 3, 2),
    ]
    best, have, widened = [], set(), 0
    blocked = list(exclude or [])
    for n, (stage_kws, bcap, ccap, min_hits) in enumerate(stages):
        if len(best) >= TARGET_MIN or len(best) >= MAX_ITEMS:
            break
        got = pick(products, stage_kws, avoid, min_price, max_price,
                   need=MAX_ITEMS - len(best), exclude=blocked + list(have),
                   require_any=require_any, primary=base,
                   brand_cap=bcap, combo_cap=ccap, min_hits=min_hits,
                   scope_any=scope_any, must_any=(base if n else None))
        added = 0
        for it in got:
            if it["i"] in have or len(best) >= MAX_ITEMS:
                continue
            best.append(it)
            have.add(it["i"])
            added += 1
        if added:
            widened = n
    return best[:MAX_ITEMS], widened


# ---------------------------------------------------------------------------
def load_products():
    with open(PRODUCTS, encoding="utf-8") as f:
        return json.load(f)


def previous():
    try:
        with open(OUT, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def build(products):  # noqa: C901
    naver_ok = naver_cnt = 0
    trends = google_trends_kr()
    time.sleep(0.2)

    scored = []
    for cat in TAXONOMY:
        suggestions = []
        for q in cat["seeds"]:
            got = naver_suggest(q)
            if got:
                naver_ok += 1
                naver_cnt += len(got)
            else:
                got = google_suggest(q)
            suggestions.extend(got)
            time.sleep(0.1)
        score, signals = score_category(cat, suggestions, trends)
        scored.append((score, signals, cat))
    scored.sort(key=lambda x: -x[0])

    cats, thin, total_items = [], [], 0
    for score, signals, cat in scored:
        groups = []
        for g in cat["groups"]:
            leaves = []
            used = set()
            for lf in g["leaves"]:
                items, widened = match_leaf(products, cat, g, lf, exclude=used)
                used.update(it["i"] for it in items)
                if len(items) < MIN_ITEMS:
                    thin.append(f"{cat['title']} > {g['title']} > {lf['title']} ({len(items)})")
                    continue
                total_items += len(items)
                leaves.append(dict(id=lf["id"], emoji=lf.get("emoji") or "•", title=lf["title"],
                                   count=len(items), widened=widened > 0, items=items))
            if leaves:
                groups.append(dict(id=g["id"], emoji=g.get("emoji") or "•", title=g["title"],
                                   count=len(leaves), leaves=leaves))
        if groups:
            cats.append(dict(id=cat["id"], emoji=cat["emoji"], title=cat["title"],
                             sub=cat["sub"], why=cat["why"], score=score,
                             signals=signals,
                             people_key=f"need_{cat['id']}",
                             groups=groups,
                             leaves=sum(len(g["leaves"]) for g in groups)))

    live = naver_ok > 0
    now = datetime.now(KST)
    return dict(
        schema=3,
        generated_at=now.strftime("%Y-%m-%d %H:%M:%S"),
        generated_label=now.strftime("%m월 %d일 %H:%M").replace(" 0", " "),
        live=live,
        total_items=total_items,
        categories=cats,
    ), thin


def main():
    products = load_products()
    data, thin = build(products)
    if thin:
        print("[warn] 상품 2개 미만으로 빠진 세부 단계:", len(thin), file=sys.stderr)
        for t in thin:
            print("   -", t, file=sys.stderr)

    if not data["live"]:
        prev = previous()
        if prev and prev.get("categories"):
            print("[warn] 네트워크 신호 없음 → 기존 painpoints.json 유지", file=sys.stderr)
            return 0

    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, OUT)
    print("categories:", len(data["categories"]),
          "· groups:", sum(len(c["groups"]) for c in data["categories"]),
          "· leaves:", sum(c["leaves"] for c in data["categories"]),
          "· items:", data["total_items"],
          "· live:", data["live"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
