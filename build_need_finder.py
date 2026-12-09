# -*- coding: utf-8 -*-
"""data/painpoints.json + data/products.json → need-finder.html

'결핍 처방전' 한 장. 방문자가 지금 제일 불편한 것을 고르면
painpoint_radar.py 가 실제 검색 신호로 매칭해 둔 꿀템 3~5개를 처방한다.
데이터가 없으면 products.json 만으로 즉석에서 최소 처방을 만든다(빌드가 죽지 않게).
"""
import json
import os
import re
from datetime import datetime, timedelta, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
PP = os.path.join(DATA, "painpoints.json")
PRODUCTS = os.path.join(DATA, "products.json")
OUT = os.path.join(BASE, "need-finder.html")
KST = timezone(timedelta(hours=9))

FALLBACK_PAIN = [
    dict(id="cold", emoji="🥶", title="원룸 외풍·냉기", sub="문틈으로 새는 바람, 발끝부터 시린 방",
         why="외풍은 틈을 막고, 몸은 국소적으로 데우는 쪽이 체감이 빠릅니다.",
         keywords=["문풍지", "단열", "온풍기", "히터", "전기요", "핫팩"]),
    dict(id="ache", emoji="🦴", title="목·어깨·손목 뻐근함", sub="하루 종일 앉아 있어 굳은 목과 손목",
         why="굳은 곳을 풀어 주는 도구 하나면 매일 10분이 달라집니다.",
         keywords=["마사지", "안마", "목베개", "찜질", "폼롤러"]),
    dict(id="dry", emoji="💧", title="건조함·정전기", sub="입술 갈라지고 손잡이 잡을 때 따끔",
         why="습도는 가습기로 올리고, 피부는 보습으로 막는 조합이 기본입니다.",
         keywords=["가습", "보습", "핸드크림", "립밤"]),
    dict(id="car", emoji="🚗", title="차 안 냄새·먼지", sub="시동 걸 때마다 올라오는 퀴퀴함",
         why="냄새는 발생원 청소 + 환기, 먼지는 흡입, 마무리는 은은한 방향으로 잡습니다.",
         keywords=["차량", "방향제", "디퓨저", "에어건"]),
    dict(id="cook", emoji="🍳", title="자취 밥·간식 귀찮음", sub="배는 고픈데 설거지가 싫은 밤",
         why="한 그릇 요리를 기계에 맡기면 설거지까지 줄어듭니다.",
         keywords=["밀키트", "에어프라이어", "찜기", "쿠커"]),
    dict(id="desk", emoji="💻", title="책상·수납 난장판", sub="넘치는 케이블, 갈 곳 없는 잡동사니",
         why="'넣을 자리'를 먼저 만들면 정리는 그다음에 저절로 됩니다.",
         keywords=["정리", "수납", "선반", "트롤리"]),
    dict(id="gift", emoji="🎁", title="선물 고르기 막막함", sub="연말인데 뭘 줘야 할지 모르겠을 때",
         why="예산과 대상만 정하면 남는 건 '무난하게 실패 없는' 세트입니다.",
         keywords=["선물", "세트", "머그", "텀블러"]),
    dict(id="noise", emoji="🎧", title="소음·집중 안 됨", sub="윗집 발소리, 옆방 통화 소리",
         why="소리는 '막는 것'과 '덮는 것' 두 갈래로 나눠 접근하면 답이 빨리 나옵니다.",
         keywords=["층간소음", "귀마개", "노이즈캔슬링", "매트"]),
    dict(id="laundry", emoji="🧺", title="빨래·청소 귀찮음", sub="말릴 곳도 없고 매일 쌓이는 빨래",
         why="'매일 조금'이 어려우면 기계에 넘기는 게 결국 오래 갑니다.",
         keywords=["건조기", "청소기", "다리미", "빨래"]),
    dict(id="sleep", emoji="😴", title="잠이 안 오는 밤", sub="누워서 뒤척이는 새벽 2시",
         why="빛·소리·온도를 하나씩 막으면 잠드는 시간이 앞당겨집니다.",
         keywords=["베개", "안대", "무드등", "커튼"]),
]


def rate_of(row):
    try:
        p = int(str(row.get("p", "0")).replace(",", "") or 0)
        o = int(str(row.get("o", "0")).replace(",", "") or 0)
        if o > p > 0:
            return round((1 - p / o) * 100)
    except Exception:
        pass
    return 0


def fallback_data(products):
    cats = []
    for rank, cat in enumerate(FALLBACK_PAIN, 1):
        items = []
        for row in products:
            t = row.get("n") or ""
            hits = [k for k in cat["keywords"] if k in t]
            if not hits or not row.get("u") or not row.get("g"):
                continue
            items.append((len(hits), rate_of(row), row))
        items.sort(key=lambda x: (-x[0], -x[1]))
        picks = []
        for _h, rate, row in items[:4]:
            picks.append(dict(i=row.get("i"), n=row.get("n"), s=row.get("s") or "",
                              p=row.get("p"), o=row.get("o") or "", rate=rate,
                              g=row.get("g"), u=row.get("u"),
                              clicks=int(row.get("clicks") or 0)))
        cats.append(dict(id=cat["id"], emoji=cat["emoji"], title=cat["title"],
                         sub=cat["sub"], why=cat["why"], score=0.0, rank=rank,
                         search_signals=0, trend_hits=[], chips=[], items=picks))
    now = datetime.now(KST)
    return dict(schema=2, generated_at=now.strftime("%Y-%m-%d %H:%M:%S"),
                generated_label=now.strftime("%m월 %d일 %H:%M").replace(" 0", " "),
                live=False, total_signals=0, sources={}, top=None, categories=cats)


def load():
    products = json.load(open(PRODUCTS, encoding="utf-8"))
    try:
        data = json.load(open(PP, encoding="utf-8"))
        if not data.get("categories"):
            raise ValueError("empty")
    except Exception:
        data = fallback_data(products)
    # 상품이 3개 미만인 결핍은 처방전으로 내보내지 않는다.
    cats = [c for c in data["categories"] if len(c.get("items") or []) >= 3]
    data["categories"] = cats or data["categories"]
    return data, len(products)


# ---------------------------------------------------------------------------
TEMPLATE = r"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<title>결핍 처방전 | 지금 제일 불편한 것 고르면 꿀템 3초 처방</title>
<meta name="description" content="원룸 외풍, 목·어깨 뻐근함, 차 안 냄새, 자취 밥 귀찮음까지. 지금 제일 불편한 결핍을 고르면 실제 제휴 꿀템 3~5개를 바로 처방합니다. 매일 새벽 검색 트렌드로 자동 갱신." />
<meta property="og:title" content="🩺 오늘의 결핍 처방전 | Buying sense" />
<meta property="og:description" content="지금 제일 불편한 결핍을 고르면 꿀템 3~5개를 바로 처방합니다." />
<meta property="og:type" content="website" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800;900&family=Nanum+Pen+Script&display=swap" rel="stylesheet" />
<style>
  :root{
    --paper:#FBF7EC; --paper-2:#FFFDF7; --ink:#1E2320; --muted:#6C6A62; --line:#DED5C2;
    --green:#0E7C66; --green-dark:#0A5F4E; --green-soft:#E4F2EC;
    --stamp:#C9403A; --mustard:#E8A83B;
    --shadow:0 18px 40px -22px rgba(30,35,32,.45);
  }
  *{box-sizing:border-box}
  html{-webkit-text-size-adjust:100%}
  body{
    margin:0; color:var(--ink); background:
      radial-gradient(circle at 12% 6%, #FFF8E6 0, transparent 45%),
      radial-gradient(circle at 88% 0%, #EAF4EF 0, transparent 40%),
      var(--paper);
    font-family:'Noto Sans KR', -apple-system, BlinkMacSystemFont, system-ui, sans-serif;
    -webkit-font-smoothing:antialiased;
    padding-bottom:calc(28px + env(safe-area-inset-bottom));
  }
  a{color:inherit;text-decoration:none}
  .wrap{max-width:980px;margin:0 auto;padding:0 16px}
  /* ---------- 상단 바 ---------- */
  .topbar{position:sticky;top:0;z-index:40;backdrop-filter:blur(10px);
    background:rgba(251,247,236,.86);border-bottom:1px solid var(--line)}
  .topbar-in{display:flex;align-items:center;justify-content:space-between;gap:10px;
    max-width:980px;margin:0 auto;padding:10px 16px}
  .brand{display:flex;align-items:center;gap:9px;font-weight:900;letter-spacing:-.02em;font-size:15px}
  .brand img{width:30px;height:30px;border-radius:9px;object-fit:cover;border:1px solid var(--line)}
  .brand span small{display:block;font-size:10.5px;font-weight:600;color:var(--muted);letter-spacing:0}
  .btn-store{flex:0 0 auto;background:var(--green);color:#fff;font-size:12px;font-weight:800;
    padding:9px 13px;border-radius:11px;border:1px solid var(--green-dark);white-space:nowrap}
  .btn-store:hover{background:var(--green-dark)}
  /* ---------- 히어로 ---------- */
  .hero{padding:26px 0 6px}
  .kicker{display:inline-flex;align-items:center;gap:7px;font-size:11.5px;font-weight:800;
    letter-spacing:.06em;color:var(--green-dark);background:var(--green-soft);
    border:1px solid #C9E3D8;border-radius:999px;padding:6px 11px}
  .dot{width:7px;height:7px;border-radius:50%;background:var(--green);box-shadow:0 0 0 0 rgba(14,124,102,.5);
    animation:pulse 2.2s infinite}
  @keyframes pulse{0%{box-shadow:0 0 0 0 rgba(14,124,102,.45)}70%{box-shadow:0 0 0 9px rgba(14,124,102,0)}100%{box-shadow:0 0 0 0 rgba(14,124,102,0)}}
  h1{margin:14px 0 0;font-size:clamp(27px,7.2vw,42px);line-height:1.16;letter-spacing:-.035em;font-weight:900}
  h1 em{font-style:normal;position:relative;white-space:nowrap}
  h1 em::after{content:"";position:absolute;left:-2px;right:-2px;bottom:2px;height:9px;
    background:linear-gradient(90deg,rgba(232,168,59,.55),rgba(232,168,59,.22));z-index:-1;border-radius:3px}
  .lede{margin:11px 0 0;color:#4B4A44;font-size:14.5px;line-height:1.62;max-width:34em}
  .meta-line{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px;font-size:11.5px;color:var(--muted)}
  .meta-line span{background:var(--paper-2);border:1px solid var(--line);border-radius:8px;padding:5px 9px;font-weight:600}
  .meta-line b{color:var(--ink);font-weight:800}
  /* ---------- STEP 1 ---------- */
  .step{display:flex;align-items:baseline;gap:9px;margin:30px 0 12px}
  .step .no{font-size:11px;font-weight:900;letter-spacing:.14em;color:var(--stamp)}
  .step h2{margin:0;font-size:16.5px;letter-spacing:-.02em;font-weight:900}
  .step p{margin:0;font-size:11.5px;color:var(--muted);font-weight:600}
  .grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
  @media(min-width:620px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
  @media(min-width:900px){.grid{grid-template-columns:repeat(5,minmax(0,1fr))}}
  .tile{position:relative;text-align:left;cursor:pointer;background:var(--paper-2);
    border:1.5px solid var(--line);border-radius:16px;padding:13px 12px 12px;min-height:132px;
    display:flex;flex-direction:column;gap:6px;transition:transform .16s,border-color .16s,box-shadow .16s;
    font-family:inherit;color:inherit;overflow:hidden}
  .tile:hover{transform:translateY(-2px);border-color:#B9CDBF;box-shadow:0 10px 20px -16px rgba(30,35,32,.5)}
  .tile[aria-pressed="true"]{border-color:var(--green);background:#F3FAF6;
    box-shadow:0 0 0 3px rgba(14,124,102,.14)}
  .tile .emo{font-size:25px;line-height:1}
  .tile .tt{font-size:13.5px;font-weight:900;letter-spacing:-.02em;line-height:1.28}
  .tile .ss{font-size:11px;color:var(--muted);line-height:1.4;font-weight:500}
  .tile .base{margin-top:auto;display:flex;align-items:center;gap:6px;font-size:10px;
    font-weight:800;color:#8A877C;letter-spacing:.01em}
  .bar{height:4px;border-radius:3px;background:#EAE2D0;flex:1;overflow:hidden}
  .bar i{display:block;height:100%;background:linear-gradient(90deg,var(--green),#5FB79B);border-radius:3px}
  .flag{position:absolute;top:0;right:0;background:var(--stamp);color:#fff;font-size:9px;font-weight:900;
    letter-spacing:.04em;padding:3px 7px;border-bottom-left-radius:9px}
  .tile[aria-pressed="true"] .flag{background:var(--green-dark)}
  /* ---------- 처방전 ---------- */
  .rx{margin:26px 0 0;position:relative;background:var(--paper-2);border:1px solid var(--line);
    border-radius:6px 6px 20px 20px;box-shadow:var(--shadow);overflow:hidden}
  .rx::before{content:"";position:absolute;left:0;right:0;top:0;height:7px;
    background:repeating-linear-gradient(135deg,var(--green) 0 12px,#127E67 12px 24px)}
  .rx-head{padding:20px 18px 14px;border-bottom:2px dashed var(--line);position:relative}
  .rx-head .row1{display:flex;align-items:flex-start;justify-content:space-between;gap:12px}
  .rx-tag{font-size:10.5px;font-weight:900;letter-spacing:.18em;color:var(--green-dark)}
  .rx-no{font-size:10px;color:#9A968A;font-weight:700;letter-spacing:.06em;margin-top:3px}
  .stamp{transform:rotate(-7deg);border:2.5px solid var(--stamp);color:var(--stamp);
    border-radius:10px;padding:5px 9px;font-size:10.5px;font-weight:900;letter-spacing:.06em;
    line-height:1.2;text-align:center;opacity:.9;white-space:nowrap}
  .stamp b{display:block;font-size:15px;letter-spacing:.02em}
  .rx-title{display:flex;align-items:center;gap:10px;margin-top:14px}
  .rx-title .emo{font-size:30px;line-height:1}
  .rx-title h3{margin:0;font-size:clamp(19px,5.2vw,25px);letter-spacing:-.03em;font-weight:900;line-height:1.24}
  .rx-title p{margin:3px 0 0;font-size:12px;color:var(--muted);font-weight:600}
  .rx-note{margin:14px 0 0;background:#FFF9EC;border:1px dashed #E4D3A5;border-radius:12px;
    padding:11px 13px;font-family:'Nanum Pen Script', cursive;font-size:16.5px;line-height:1.5;color:#5B4A28}
  .rx-note b{font-family:'Noto Sans KR',sans-serif;font-size:11px;font-weight:900;color:#A9832F;
    letter-spacing:.1em;display:block;margin-bottom:3px}
  .rx-body{padding:8px 14px 4px}
  .rx-item{display:flex;gap:12px;align-items:stretch;padding:13px 4px;border-bottom:1px dashed var(--line)}
  .rx-item:last-child{border-bottom:0}
  .idx{flex:0 0 22px;font-size:11px;font-weight:900;color:#B6AF9D;padding-top:3px;letter-spacing:.04em}
  .thumb{flex:0 0 74px;width:74px;height:74px;border-radius:12px;overflow:hidden;background:#EFE9DA;
    border:1px solid var(--line);display:flex;align-items:center;justify-content:center;font-size:22px}
  .thumb img{width:100%;height:100%;object-fit:cover;display:block}
  .info{flex:1;min-width:0;display:flex;flex-direction:column;gap:5px}
  .name{font-size:12.8px;font-weight:700;line-height:1.42;letter-spacing:-.01em;
    display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
  .price{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:11px;color:var(--muted)}
  .price b{font-size:15px;font-weight:900;color:var(--ink);letter-spacing:-.02em}
  .price s{color:#A9A496;font-size:11px}
  .off{background:#FDECE9;color:var(--stamp);font-weight:900;font-size:10px;padding:2px 6px;border-radius:5px}
  .pop{color:#8A877C;font-weight:700;font-size:10px}
  .go{margin-top:auto;display:inline-flex;align-items:center;gap:5px;align-self:flex-start;
    background:var(--green);color:#fff;font-size:11.5px;font-weight:800;padding:8px 12px;border-radius:9px;
    border:1px solid var(--green-dark);transition:background .15s}
  .go:hover{background:var(--green-dark)}
  .rx-foot{border-top:2px dashed var(--line);padding:14px 18px 18px;background:
    linear-gradient(180deg,rgba(228,242,236,.35),rgba(228,242,236,.75))}
  .chips-label{font-size:10.5px;font-weight:900;letter-spacing:.1em;color:var(--green-dark);margin-bottom:7px}
  .chips{display:flex;flex-wrap:wrap;gap:6px}
  .chip{background:#fff;border:1px solid #CBE0D5;color:#2F5A4C;font-size:11px;font-weight:700;
    padding:5px 9px;border-radius:999px}
  .sign{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:14px;
    font-size:10.5px;color:var(--muted);font-weight:700}
  .sign .pen{font-family:'Nanum Pen Script',cursive;font-size:17px;color:#4A5B52}
  /* ---------- 하단 ---------- */
  .tail{margin:26px 0 0;display:grid;gap:10px}
  .cta{display:flex;align-items:center;justify-content:space-between;gap:12px;background:#1E2320;color:#fff;
    border-radius:16px;padding:16px 18px}
  .cta .t{font-size:11px;font-weight:800;color:#9EE0CB;letter-spacing:.08em}
  .cta .d{font-size:14px;font-weight:900;margin-top:3px;letter-spacing:-.02em}
  .cta span.arrow{font-size:18px}
  .small{display:flex;gap:8px;flex-wrap:wrap;font-size:11px;color:var(--muted);font-weight:600}
  .small a{background:var(--paper-2);border:1px solid var(--line);border-radius:9px;padding:7px 10px}
  .disclaimer{margin:16px 0 0;font-size:10.5px;line-height:1.7;color:#8A877C}
  .disclaimer b{color:#5F5D55}
  .empty{padding:26px 18px;text-align:center;color:var(--muted);font-size:13px}
  .fade{animation:fade .35s ease-out both}
  @keyframes fade{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
  @media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
</head>
<body>

<div class="topbar">
  <div class="topbar-in">
    <a class="brand" href="./index.html">
      <img src="./logo.png" alt="Buying sense" />
      <span>Buying sense<small>결핍 처방전</small></span>
    </a>
    <a class="btn-store" href="./store.html">전체 상품관 →</a>
  </div>
</div>

<main class="wrap">
  <section class="hero">
    <span class="kicker"><i class="dot"></i>오늘 업데이트된 결핍 트렌드 · __UPDATED__ KST</span>
    <h1>지금 제일 불편한 거,<br /><em>3초 만에 처방</em>해 드립니다</h1>
    <p class="lede">
      지난밤 사람들이 실제로 검색한 불편을 모아 <b>결핍 __CAT_COUNT__종</b>으로 정리했습니다.
      하나만 누르면 그 불편을 덜어 줄 꿀템 3~5개를 바로 꺼내 드립니다.
    </p>
    <div class="meta-line">
      <span>실시간 검색 신호 <b>__SIGNALS__건</b></span>
      <span>매칭 상품 <b>__PRODUCT_COUNT__개</b> 중에서</span>
      <span>매일 <b>07:00</b> 자동 갱신</span>
    </div>
  </section>

  <div class="step">
    <span class="no">STEP 1</span>
    <h2>지금 제일 불편한 결핍을 고르세요</h2>
    <p class="hide-sm">검색량 순</p>
  </div>
  <div class="grid" id="tiles" role="group" aria-label="결핍 선택"></div>

  <section id="rxWrap" aria-live="polite"></section>

  <div class="tail">
    <a class="cta" href="./store.html">
      <div>
        <div class="t">MORE GOODS</div>
        <div class="d">처방템 말고 더 둘러보기 — 전체 __PRODUCT_COUNT__개 상품관</div>
      </div>
      <span class="arrow" aria-hidden="true">→</span>
    </a>
    <div class="small">
      <a href="./index.html">← 홈</a>
      <a href="./gift-picker.html">🎁 선물 자판기</a>
      <a href="./living-test.html">🏠 자취력 테스트</a>
      <a href="./hot-deals.html">🔥 반값 특가</a>
    </div>
    <p class="disclaimer">
      <b>※</b> 본 사이트는 <b>네이버 쇼핑커넥트</b> 및 <b>쿠팡 파트너스</b> 활동의 일환으로,
      링크를 통한 구매 시 일정액의 수수료를 제공받을 수 있습니다.
      가격·재고·상세 스펙은 판매처 사정에 따라 변동될 수 있으니 최종 구매 전 상세페이지를 확인해 주세요.
      처방은 검색 신호와 상품 키워드 매칭으로 자동 생성되며, 의학적 조언이 아닙니다.
    </p>
  </div>
</main>

<script>
window.__PP = __PP_JSON__;
</script>
<script>
(function () {
  "use strict";
  var PP = window.__PP || { categories: [] };
  var cats = PP.categories || [];
  var maxScore = cats.reduce(function (m, c) { return Math.max(m, Number(c.score) || 0); }, 1);
  var tilesEl = document.getElementById("tiles");
  var rxWrap = document.getElementById("rxWrap");
  var current = null;

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function won(v) {
    if (v == null || v === "") return "";
    return String(v).replace(/[^0-9]/g, "").replace(/\B(?=(\d{3})+(?!\d))/g, ",") + "원";
  }
  function emojiFor(cat) { return cat.emoji || "🩺"; }

  if (!cats.length) {
    tilesEl.innerHTML = '<div class="empty">처방 데이터를 준비 중입니다. 잠시 뒤 새로고침해 주세요.</div>';
    return;
  }

  // ---- STEP 1: 결핍 타일 ----
  tilesEl.innerHTML = cats.map(function (c, i) {
    var pct = Math.max(12, Math.round((Number(c.score) || 0) / maxScore * 100));
    var flag = i === 0 ? '<span class="flag">오늘 1위</span>' : "";
    return '<button class="tile" type="button" data-cat="' + esc(c.id) + '" aria-pressed="false" id="tile-' + esc(c.id) + '">' +
      flag +
      '<span class="emo" aria-hidden="true">' + emojiFor(c) + '</span>' +
      '<span class="tt">' + esc(c.title) + '</span>' +
      '<span class="ss">' + esc(c.sub || "") + '</span>' +
      '<span class="base"><span class="bar"><i style="width:' + pct + '%"></i></span>' +
      (c.search_signals ? '검색신호 ' + c.search_signals : '기본 처방') + '</span>' +
      '</button>';
  }).join("");

  function itemHtml(it, n) {
    var img = it.g ? '<img src="' + esc(it.g) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.style.display=\'none\'" />' : "";
    var off = it.rate ? '<span class="off">' + it.rate + '% ↓</span>' : "";
    var orig = (it.o && it.rate) ? '<s>' + won(it.o) + '</s>' : "";
    var pop = (it.clicks && it.clicks > 0) ? '<span class="pop">방문자 클릭 ' + it.clicks + '</span>' : "";
    var isCoupang = String(it.u || "").indexOf("coupang") > -1 || String(it.u || "").indexOf("coupa.ng") > -1;
    return '<div class="rx-item">' +
      '<div class="idx">' + String(n + 1).padStart(2, "0") + '</div>' +
      '<div class="thumb">' + (img || "🧴") + '</div>' +
      '<div class="info">' +
        '<div class="name">' + esc(it.n) + '</div>' +
        '<div class="price"><b>' + won(it.p) + '</b>' + orig + off + pop + '</div>' +
        '<a class="go" href="' + esc(it.u) + '" target="_blank" rel="noopener sponsored nofollow" ' +
           'data-idx="' + esc(it.i) + '">' + (isCoupang ? "쿠팡에서 보기" : "제휴링크로 열기") + ' ↗</a>' +
      '</div></div>';
  }

  function render(cat) {
    var items = cat.items || [];
    if (!items.length) {
      rxWrap.innerHTML = '<div class="rx fade"><div class="empty">이 결핍은 아직 처방할 상품을 고르는 중입니다.</div></div>';
      return;
    }
    var chips = (cat.chips && cat.chips.length) ? cat.chips : [];
    var chipsHtml = chips.length
      ? '<div class="chips-label">요즘 이렇게 검색했어요</div><div class="chips">' +
        chips.map(function (s) { return '<span class="chip">🔎 ' + esc(s) + '</span>'; }).join("") + '</div>'
      : "";
    var stamp = cat.rank === 1
      ? '<div class="stamp"><b>1위</b>결핍</div>'
      : '<div class="stamp"><b>' + (cat.rank || "") + '</b>위 결핍</div>';

    rxWrap.innerHTML =
      '<article class="rx fade" aria-labelledby="rxTitle">' +
        '<div class="rx-head">' +
          '<div class="row1">' +
            '<div><div class="rx-tag">PRESCRIPTION · 결핍 처방전</div>' +
              '<div class="rx-no">NO. ' + esc(PP.generated_at ? String(PP.generated_at).slice(0, 10).replace(/-/g, "") : "") +
              '-' + esc(cat.id).toUpperCase() + ' · 발행 ' + esc(PP.generated_label || "") + ' KST</div></div>' +
            stamp +
          '</div>' +
          '<div class="rx-title"><span class="emo" aria-hidden="true">' + emojiFor(cat) + '</span>' +
            '<div><h3 id="rxTitle">' + esc(cat.title) + '</h3><p>' + esc(cat.sub || "") + '</p></div></div>' +
          '<div class="rx-note"><b>처방 노트</b>' + esc(cat.why || "지금 가장 자주 검색된 불편에 맞춰 골랐습니다.") + '</div>' +
        '</div>' +
        '<div class="rx-body">' + items.map(itemHtml).join("") + '</div>' +
        '<div class="rx-foot">' + chipsHtml +
          '<div class="sign"><span>위 처방은 검색 신호와 상품 데이터로 자동 생성되었습니다.</span>' +
          '<span class="pen">Buying sense 🩺</span></div>' +
        '</div>' +
      '</article>';
  }

  function select(id) {
    var cat = cats.filter(function (c) { return c.id === id; })[0];
    if (!cat) return;
    current = id;
    Array.prototype.forEach.call(tilesEl.querySelectorAll(".tile"), function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-cat") === id ? "true" : "false");
    });
    render(cat);
    var y = rxWrap.getBoundingClientRect().top + window.pageYOffset - 64;
    window.scrollTo({ top: y, behavior: "smooth" });
  }

  tilesEl.addEventListener("click", function (e) {
    var b = e.target.closest(".tile");
    if (b) select(b.getAttribute("data-cat"));
  });

  // 첫 화면부터 처방 한 장이 보이게 (가장 뜨거운 결핍)
  select(cats[0].id);
  window.scrollTo({ top: 0, behavior: "auto" });
})();
</script>

<!-- 방문·클릭 집계 (store.html 과 같은 abacus 네임스페이스, ?me=1 본인 제외) -->
<script>
(function () {
  try {
    try {
      var qp = new URLSearchParams(location.search);
      if (qp.get("me") === "1") {
        localStorage.setItem("sc_ignore_me", "1");
        var t = document.createElement("div");
        t.textContent = "✅ 내 기기 방문·클릭 집계 제외 완료!";
        t.style.cssText = "position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:#03c75a;color:#fff;padding:10px 16px;border-radius:12px;font-size:13px;font-weight:700;z-index:99999;box-shadow:0 4px 14px rgba(0,0,0,.25)";
        document.body.appendChild(t);
        setTimeout(function () { t.remove(); }, 3500);
      } else if (qp.get("me") === "0") {
        localStorage.removeItem("sc_ignore_me");
      }
      if (localStorage.getItem("sc_ignore_me") === "1") return;
    } catch (e) {}
    var NS = "sweet-cucumber-shoping-v1";
    var BASE = "https://abacus.jasoncameron.dev/hit/" + NS + "/";
    var kst = new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10);
    function ping(k) {
      fetch(BASE + k, { mode: "no-cors", keepalive: true }).catch(function () {});
    }
    if (!sessionStorage.getItem("sc_pv_need_finder_" + kst)) {
      sessionStorage.setItem("sc_pv_need_finder_" + kst, "1");
      ping("total_views");
      ping("views_need_finder");
      ping("day_" + kst);
      ping("day_" + kst + "_need_finder");
    }
    if (!localStorage.getItem("sc_uv_v1")) {
      localStorage.setItem("sc_uv_v1", "1");
      ping("unique_visitors");
    }
    var last = 0;
    // 링크 클릭은 click 이벤트로만 집계한다(pointerdown 사용 안 함).
    document.addEventListener("click", function (e) {
      var a = e.target && e.target.closest ? e.target.closest("a[data-idx]") : null;
      if (!a) return;
      var now = Date.now();
      if (now - last < 700) return;
      last = now;
      var idx = Number(a.getAttribute("data-idx"));
      ping("product_clicks");
      ping("clicks_" + kst);
      ping("clicks_page_need_finder");
      if (!isNaN(idx) && idx >= 0) {
        ping("prod_" + idx);
        ping("grp_" + Math.floor(idx / 32));
      }
    }, true);
  } catch (e) {}
})();
</script>
</body>
</html>
"""


def main():
    data, product_count = load()
    cats = data["categories"]
    signs = data.get("total_signals") or 0
    updated = data.get("generated_label") or datetime.now(KST).strftime("%m월 %d일 %H:%M")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    html = (TEMPLATE
            .replace("__PP_JSON__", payload)
            .replace("__UPDATED__", updated)
            .replace("__SIGNALS__", f"{signs:,}")
            .replace("__PRODUCT_COUNT__", f"{product_count:,}")
            .replace("__CAT_COUNT__", str(len(cats))))

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)

    print("need-finder.html:", len(html), "bytes ·", len(cats), "deficiencies ·",
          sum(len(c["items"]) for c in cats), "prescription items")
    for c in cats:
        if len(c["items"]) < 3:
            print("[warn] 처방 3개 미만:", c["title"], len(c["items"]))


if __name__ == "__main__":
    main()
