# -*- coding: utf-8 -*-
"""생활 결핍 레이더 — '요즘 사람들이 실제로 검색하는 불편'을 모아 꿀템과 연결한다.

수집하는 공개 신호(로그인·키 없이 쓰는 엔드포인트만):
  1) 네이버 자동완성  https://ac.search.naver.com/nx/ac  (국내 검색 수요의 실시간 반영)
  2) 구글 자동완성    https://suggestqueries.google.com/complete/search  (네이버 실패 시 대체 + 보강)
  3) 구글 트렌드 RSS  https://trends.google.com/trending/rss?geo=KR  (오늘의 급상승 검색어)

결핍 카테고리마다 시드 검색어를 던져 돌아온 자동완성 문장을 모으고,
'해결 아이템을 찾는 말'(추천·제거·해결·마사지·보호대 …)이 붙은 제안이 많을수록
실제 수요가 큰 결핍으로 점수를 준다. 그 결핍을 해결할 상품은 data/products.json
(1,187개)에서 제목 키워드로 매칭해 3~5개를 고른다.

결과: data/painpoints.json  (build_need_finder.py 가 need-finder.html 로 굽는다)
네트워크가 전부 실패해도 죽지 않는다 — 시드 목록 기반 폴백으로 점수를 만들고
live=false 로 표시하며, 기존 painpoints.json 이 있으면 그쪽을 유지한다.
"""
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE_DIR)
PRODUCTS = os.path.join(BASE_DIR, "products.json")
OUT = os.path.join(BASE_DIR, "painpoints.json")

KST = timezone(timedelta(hours=9))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

# ---------------------------------------------------------------------------
# 결핍 카테고리 정의
#   seeds   : 자동완성에 던질 시드 검색어 (사람들이 실제로 칠 법한 말)
#   intent  : 자동완성 결과가 '해결책을 찾는 검색'일 때 붙는 말 — 수요 가중치
#   keywords: products.json 제목에서 이 결핍을 해결하는 상품을 찾는 말
#   avoid   : 키워드가 걸려도 이 결핍과 무관한 상품을 빼는 말
# ---------------------------------------------------------------------------
CATEGORIES = [
    dict(
        id="cold", emoji="🥶", title="외풍 때문에 추워요",
        sub="문틈으로 새는 바람, 발끝부터 시린 방",
        why="외풍은 틈을 막고, 몸은 국소적으로 데우는 쪽이 체감이 빠릅니다.",
        seeds=["원룸 외풍", "외풍 차단", "겨울 난방비", "발 시려울때", "전기히터 추천"],
        intent=["차단", "막는", "방법", "추천", "히터", "난로", "온풍기", "담요", "매트", "양말"],
        keywords=["외풍", "문풍지", "단열", "온풍기", "히터", "난로", "전기요", "전기매트",
                  "온수매트", "발난로", "핫팩", "손난로", "방한", "기모", "극세사", "담요",
                  "패딩", "무릎담요", "온열"],
        boost=[("문풍지", 26), ("단열", 22)],
        avoid=["에어프라이어"],
    ),
    dict(
        id="ache", emoji="🦴", title="목·손목이 뻐근해요",
        sub="하루 종일 앉아 있어 굳은 목과 손목",
        why="굳은 곳을 풀어 주는 도구 하나면 매일 10분이 달라집니다.",
        seeds=["목 어깨", "어깨 결림", "손목 통증", "거북목", "마사지기 추천"],
        intent=["마사지", "안마", "보호대", "찜질", "스트레칭", "파스", "베개", "추천", "완화"],
        keywords=["마사지", "안마", "목베개", "경추", "어깨", "손목", "보호대", "찜질",
                  "온열", "파스", "폼롤러", "스트레칭", "거북목", "테라건", "마사지건",
                  "저주파", "EMS"],
        avoid=[],
    ),
    dict(
        id="dry", emoji="💧", title="방이 너무 건조해요",
        sub="입술 갈라지고 손잡이 잡을 때 따끔",
        why="습도는 가습기로 올리고, 피부는 세라마이드·보습으로 막는 조합이 기본입니다.",
        seeds=["가습기", "피부 건조", "정전기 방지", "입술 갈라짐", "실내 습도"],
        intent=["가습", "습도", "보습", "추천", "크림", "립밤", "로션", "방지"],
        keywords=["가습", "습도", "보습", "수분", "크림", "로션", "립밤", "핸드크림",
                  "세럼", "앰플", "에센스", "정전기", "바디워시", "오일", "미스트"],
        boost=[("가습", 20), ("정전기", 18)],
        avoid=["에어프라이어"],
    ),
    dict(
        id="car", emoji="🚗", title="차 안이 꿉꿉해요",
        sub="시동 걸 때마다 올라오는 퀴퀴함",
        why="냄새는 발생원 청소 + 환기, 먼지는 흡입, 마무리는 은은한 방향으로 잡습니다.",
        seeds=["차 안 냄새", "차량용 방향제", "차 안 청소", "차량용 청소기", "차량 먼지"],
        intent=["제거", "빼는", "방향제", "디퓨저", "청소기", "추천", "탈취", "세차"],
        keywords=["차량", "자동차", "차안", "방향제", "디퓨저", "청소기", "에어건",
                  "탈취", "세차", "거치대", "핸들", "시트", "커버", "송풍"],
        boost=[("방향제", 16), ("에어건", 12)],
        require_any=["차량", "자동차", "차안", "세차", "송풍"],
        avoid=["아이크림", "립밤", "원룸", "차렵", "이불"],
    ),
    dict(
        id="cook", emoji="🍳", title="밥 차려먹기 귀찮아요",
        sub="배는 고픈데 설거지가 싫은 밤",
        why="한 그릇 요리를 기계에 맡기면 설거지까지 줄어듭니다.",
        seeds=["자취 요리", "간단한 요리", "에어프라이어", "전기밥솥", "혼밥 메뉴"],
        intent=["추천", "레시피", "간단", "혼밥", "자취", "에어프라이어", "밥솥"],
        keywords=["밀키트", "에어프라이어", "밥솥", "인덕션", "프라이팬", "냄비",
                  "도시락", "간식", "즉석", "쿠커", "그릴", "찜기"],
        boost=[("밀키트", 16), ("에어프라이어", 14), ("찜기", 14), ("쿠커", 14)],
        avoid=["치약", "스티커", "가습", "강아지", "반려"],
    ),
    dict(
        id="desk", emoji="💻", title="책상 위가 어지러워요",
        sub="넘치는 케이블, 갈 곳 없는 잡동사니",
        why="'넣을 자리'를 먼저 만들면 정리는 그다음에 저절로 됩니다.",
        seeds=["책상 정리", "수납 정리", "선정리", "자취방 정리", "서랍 정리"],
        intent=["정리", "수납", "선반", "정리함", "추천", "서랍", "거치"],
        keywords=["정리", "수납", "선반", "서랍", "트롤리", "행거", "박스", "책상",
                  "거치", "케이블", "선정리", "칸막이", "바구니", "진열"],
        boost=[("정리", 14), ("수납", 12)],
        avoid=["에어프라이어", "빨래", "세탁"],
    ),
    dict(
        id="gift", emoji="🎁", title="선물 고르기 막막해요",
        sub="연말인데 뭘 줘야 할지 모르겠을 때",
        why="예산과 대상만 정하면 남는 건 '무난하게 실패 없는' 세트입니다.",
        seeds=["선물 추천", "집들이 선물", "크리스마스 선물", "생일 선물", "연말 선물"],
        intent=["추천", "세트", "선물", "집들이", "크리스마스", "연말"],
        keywords=["선물", "세트", "기프트", "캘린더", "머그", "텀블러", "디퓨저",
                  "핸드크림", "양초", "쿠션", "무드등"],
        avoid=[],
    ),
    dict(
        id="noise", emoji="🎧", title="소음 때문에 집중이 안 돼요",
        sub="윗집 발소리, 옆방 통화 소리",
        why="소리는 '막는 것'과 '덮는 것' 두 갈래로 나눠 접근하면 답이 빨리 나옵니다.",
        seeds=["층간소음", "귀마개 추천", "방음", "집중 안될때", "소음 차단"],
        intent=["차단", "방음", "귀마개", "매트", "추천", "해결", "이어플러그"],
        keywords=["층간소음", "매트", "귀마개", "방음", "이어플러그", "소음",
                  "노이즈캔슬링", "헤드폰", "이어폰", "실내화", "슬리퍼"],
        boost=[("층간소음", 20), ("귀마개", 16), ("이어플러그", 16)],
        avoid=["탄소매트", "전기요", "전기매트", "방한", "귀도리", "이어워머"],
    ),
    dict(
        id="laundry", emoji="🧺", title="청소·빨래가 귀찮아요",
        sub="말릴 곳도 없고 매일 쌓이는 빨래",
        why="'매일 조금'이 어려우면 기계에 넘기는 게 결국 오래 갑니다.",
        seeds=["빨래 건조", "미니건조기", "로봇청소기", "다리미 추천", "원룸 청소기"],
        intent=["추천", "건조", "청소기", "다리미", "후기", "원룸"],
        keywords=["건조기", "청소기", "로봇", "세탁", "탈수", "빨래", "다리미", "스팀",
                  "건조대", "빨래건조"],
        avoid=["에어프라이어", "가습"],
    ),
    dict(
        id="sleep", emoji="😴", title="잠이 잘 안 와요",
        sub="누워서 뒤척이는 새벽 2시",
        why="빛·소리·온도를 하나씩 막으면 잠드는 시간이 앞당겨집니다.",
        seeds=["숙면", "잠이 안올때", "수면 베개", "숙면 영양제", "암막커튼"],
        intent=["추천", "숙면", "수면", "베개", "안대", "영양제", "커튼"],
        keywords=["베개", "안대", "수면", "숙면", "무드등", "이불", "커튼", "매트리스",
                  "토퍼", "스프레이", "영양제", "멜라토닌"],
        boost=[("베개", 16), ("안대", 16), ("커튼", 14)],
        avoid=["에어프라이어", "가습"],
    ),
]

# 오늘의 급상승 검색어가 이 결핍과 닿는지 보는 말 (구글 트렌드 KR)
TREND_WORDS = {
    "cold": ["한파", "寒波", "영하", "난방", "히터", "외풍", "동파"],
    "ache": ["디스크", "허리", "어깨", "거북목", "통증"],
    "dry": ["건조", "가습", "정전기", "습도"],
    "car": ["차량", "자동차", "주유", "세차"],
    "cook": ["요리", "레시피", "에어프라이어"],
    "desk": ["정리", "수납"],
    "gift": ["선물", "크리스마스", "연말"],
    "noise": ["층간소음", "소음"],
    "laundry": ["건조기", "청소기", "세탁"],
    "sleep": ["수면", "숙면", "불면"],
}


# ---------------------------------------------------------------------------
# 공개 엔드포인트 호출 (전부 짧은 타임아웃 + 실패 시 빈 결과)
# ---------------------------------------------------------------------------
def _get(url, timeout=7, tries=2):
    for attempt in range(tries):
        req = urllib.request.Request(url, headers={
            "User-Agent": UA,
            "Accept": "*/*",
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
    """네이버 자동완성 — 국내 실검색 수요가 그대로 드러나는 공개 JSON."""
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
    """구글 트렌드 대한민국 일간 급상승 검색어 RSS (키 불필요)."""
    raw = _get("https://trends.google.com/trending/rss?geo=KR", timeout=9)
    if not raw:
        return []
    text = raw.decode("utf-8", "replace")
    return [re.sub(r"<!\[CDATA\[|\]\]>", "", t).strip()
            for t in re.findall(r"<item>.*?<title>(.*?)</title>", text, re.S)]


# ---------------------------------------------------------------------------
# 점수화
# ---------------------------------------------------------------------------
def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u200b", "")).strip().lower()


def score_category(cat, suggestions, trend_terms):
    """자동완성 제안 → 결핍 수요 점수."""
    seen, uniq = set(), []
    for s in suggestions:
        k = norm(s)
        if k and k not in seen and len(k) <= 40:
            seen.add(k)
            uniq.append(s.strip())

    intent_hits, matched = 0, []
    seed_extra = 0
    for s in uniq:
        low = norm(s)
        hit = [w for w in cat["intent"] if w in s]
        if hit:
            intent_hits += 1
            matched.append(s)
        if any(norm(seed) in low for seed in cat["seeds"]):
            seed_extra += 1

    trend_hits = [t for t in trend_terms
                  if any(w.lower() in norm(t) for w in TREND_WORDS.get(cat["id"], []))]

    # 실검색 신호: 제안 개수 + 해결책 검색 비율 + 오늘 급상승 겹침
    score = (len(uniq) * 1.0) + (intent_hits * 2.2) + (seed_extra * 0.4)
    score += len(trend_hits) * 3.0
    return round(score, 1), uniq, matched, trend_hits


def discount_rate(row):
    try:
        p = int(str(row.get("p", "0")).replace(",", "") or 0)
        o = int(str(row.get("o", "0")).replace(",", "") or 0)
        if o > 0 and p > 0 and p < o:
            return round((1 - p / o) * 100)
    except Exception:
        pass
    return 0


def match_products(products, cat, need=5):
    """products.json 에서 이 결핍을 해결하는 상품 3~5개."""
    keywords = cat["keywords"]
    avoid = cat.get("avoid") or []
    scored = []
    for row in products:
        title = row.get("n") or ""
        if not title or not row.get("u") or not row.get("g"):
            continue
        if any(a in title for a in avoid):
            continue
        hits = [k for k in keywords if k in title]
        if not hits:
            continue
        if cat.get("require_any") and not any(w in title for w in cat["require_any"]):
            continue
        early = any(k in title[:26] for k in hits)
        rate = discount_rate(row)
        clicks = int(row.get("clicks") or 0)
        boost = 0
        for b in (cat.get("boost") or []):
            word, weight = b if isinstance(b, tuple) else (b, 12)
            if word in title:
                boost += weight
        # 키워드 적중 수 → 결핍 직결 키워드 → 제목 앞부분 → 할인율 → 클릭 순
        score = len(hits) * 10 + boost + (4 if early else 0) + min(rate, 60) * 0.12 + clicks * 1.5
        scored.append((score, rate, row, hits))
    scored.sort(key=lambda x: -x[0])

    picked, brand_count, hit_sets = [], {}, []
    for _s, rate, row, hits in scored:
        brand = (row.get("s") or "").strip()
        if brand and brand_count.get(brand, 0) >= 2:
            continue  # 같은 브랜드가 목록을 다 먹지 않게
        hset = set(hits)
        if any(hset <= prev for prev in hit_sets):
            continue  # 같은 이유로 뽑힌 상품(예: 토퍼·매트리스)이 5칸을 다 채우지 않게
        picked.append(dict(
            i=row.get("i"),
            n=row.get("n"),
            s=brand,
            p=row.get("p"),
            o=row.get("o") or "",
            rate=rate,
            g=row.get("g"),
            u=row.get("u"),
            clicks=int(row.get("clicks") or 0),
            why=cat["why"],
            hits=hits[:4],
        ))
        if brand:
            brand_count[brand] = brand_count.get(brand, 0) + 1
        hit_sets.append(hset)
        if len(picked) >= need:
            break
    return picked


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


def collect(cat_list, products):
    """카테고리별 자동완성 수집 → 점수 → 상품 매칭."""
    naver_ok = naver_cnt = google_cnt = 0
    trends = google_trends_kr()
    time.sleep(0.2)
    rows = []
    for cat in cat_list:
        suggestions = []
        per_seed = []
        for q in cat["seeds"]:
            got = naver_suggest(q)
            if got:
                naver_ok += 1
                naver_cnt += len(got)
            else:
                got = google_suggest(q)
                google_cnt += len(got)
            per_seed.extend(got)
            time.sleep(0.12)
        score, uniq, matched, trend_hits = score_category(cat, per_seed, trends)
        if not uniq:  # 신호 자체가 없으면 시드로 최소 점수
            score = 6.0 + len(cat["seeds"]) * 0.3
        rows.append((score, cat, uniq, matched, trend_hits))

    rows.sort(key=lambda r: -r[0])
    cats = []
    for rank, (score, cat, uniq, matched, trend_hits) in enumerate(rows, 1):
        items = match_products(products, cat)
        chips = (matched or uniq)[:4]
        chips = [c for c in chips if 3 < len(c) <= 28][:4]
        cats.append(dict(
            id=cat["id"], emoji=cat["emoji"], title=cat["title"], sub=cat["sub"],
            why=cat["why"], score=score, rank=rank,
            search_signals=len(uniq), trend_hits=trend_hits[:3],
            chips=chips, items=items,
        ))

    live = (naver_ok > 0) or (google_cnt > 0)
    top = cats[0] if cats else None
    now = datetime.now(KST)
    return dict(
        schema=2,
        generated_at=now.strftime("%Y-%m-%d %H:%M:%S"),
        generated_label=now.strftime("%m월 %d일 %H:%M").replace(" 0", " "),
        live=live,
        sources=dict(
            naver=dict(ok=naver_ok, suggestions=naver_cnt),
            google=dict(suggestions=google_cnt),
            trends=dict(ok=bool(trends), terms=trends[:8]),
        ),
        total_signals=sum(c["search_signals"] for c in cats),
        top=dict(id=top["id"], emoji=top["emoji"], title=top["title"],
                 score=top["score"]) if top else None,
        categories=cats,
    )


def main():
    # 카테고리 표시 순서는 실행마다 흔들리지 않게 한다(점수만 갱신).
    products = load_products()
    data = collect(CATEGORIES, products)

    bad = [c["title"] for c in data["categories"] if len(c["items"]) < 3]
    if bad:
        print("[warn] 상품이 3개 미만인 결핍:", ", ".join(bad), file=sys.stderr)

    if not data["live"]:
        prev = previous()
        if prev and prev.get("categories"):
            print("[warn] 네트워크 신호 없음 → 기존 painpoints.json 유지", file=sys.stderr)
            return 0
        print("[warn] 네트워크 신호 없음 → 시드 기반 폴백으로 기록", file=sys.stderr)

    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, OUT)
    print("painpoints:", len(data["categories"]),
          "signals:", data["total_signals"],
          "live:", data["live"],
          "top:", (data.get("top") or {}).get("title"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
