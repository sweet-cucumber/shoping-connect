# -*- coding: utf-8 -*-
"""data/painpoints.json(+data/pain_taxonomy.py) + data/products.json → need-finder.html

3단계 드릴다운: 1) 큰 결핍  2) 구체적 상황  3) 세부 해결 방식 → 꿀템 최대 10개 처방.
결핍별 '나랑 비슷한 결핍을 겪는 사람들' 숫자는 abacus need_{id} 카운터를 그대로 읽는다.
데이터가 없으면 products.json 만으로 최소 처방을 만든다(빌드가 죽지 않게).
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
PP = os.path.join(DATA, "painpoints.json")
PRODUCTS = os.path.join(DATA, "products.json")
OUT = os.path.join(BASE, "need-finder.html")
KST = timezone(timedelta(hours=9))

sys.path.insert(0, DATA)


def fallback_data(products):
    """painpoints.json 이 없을 때 사전에서 바로 최소 트리를 만든다."""
    from pain_taxonomy import TAXONOMY

    def rate(row):
        try:
            p = int(str(row.get("p", "0")).replace(",", "") or 0)
            o = int(str(row.get("o", "0")).replace(",", "") or 0)
            if o > p > 0:
                return round((1 - p / o) * 100)
        except Exception:
            pass
        return 0

    cats = []
    for cat in TAXONOMY:
        groups = []
        for g in cat["groups"]:
            leaves = []
            for lf in g["leaves"]:
                picks = []
                for row in products:
                    t = row.get("n") or ""
                    if not t or not row.get("u") or not row.get("g"):
                        continue
                    if not any(k in t for k in lf["kw"]):
                        continue
                    picks.append(dict(i=row.get("i"), n=row.get("n"), s=row.get("s") or "",
                                      p=row.get("p"), o=row.get("o") or "", rate=rate(row),
                                      g=row.get("g"), u=row.get("u"),
                                      clicks=int(row.get("clicks") or 0)))
                if len(picks) >= 2:
                    leaves.append(dict(id=lf["id"], emoji=lf.get("emoji") or "•",
                                       title=lf["title"], count=len(picks[:10]), widened=False,
                                       items=picks[:10]))
            if leaves:
                groups.append(dict(id=g["id"], emoji=g.get("emoji") or "•", title=g["title"],
                                   count=len(leaves), leaves=leaves))
        if groups:
            cats.append(dict(id=cat["id"], emoji=cat["emoji"], title=cat["title"], sub=cat["sub"],
                             why=cat["why"], score=0.0, people_key=f"need_{cat['id']}",
                             groups=groups, leaves=sum(len(g["leaves"]) for g in groups)))
    now = datetime.now(KST)
    return dict(schema=3, generated_at=now.strftime("%Y-%m-%d %H:%M:%S"),
                generated_label=now.strftime("%m월 %d일 %H:%M").replace(" 0", " "),
                live=False, total_items=sum(len(l["items"]) for c in cats
                                            for g in c["groups"] for l in g["leaves"]),
                categories=cats)


def load():
    products = json.load(open(PRODUCTS, encoding="utf-8"))
    try:
        data = json.load(open(PP, encoding="utf-8"))
        if not data.get("categories"):
            raise ValueError("empty")
    except Exception:
        data = fallback_data(products)
    return data, len(products)


# ---------------------------------------------------------------------------
TEMPLATE = r"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<title>결핍 처방전 | 지금 제일 불편한 것 고르면 꿀템 처방</title>
<meta name="description" content="외풍 때문에 추울 때, 밥 차리기 귀찮을 때, 청소가 싫을 때. 지금 제일 불편한 것을 3단계로 좁혀서 딱 맞는 꿀템을 처방합니다. 매일 아침 자동 갱신." />
<meta property="og:title" content="🩺 결핍 처방전 | Buying sense" />
<meta property="og:description" content="큰 결핍 → 상황 → 해결 방식, 3단계로 좁혀 딱 맞는 꿀템을 처방합니다." />
<meta property="og:type" content="website" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800;900&family=Nanum+Pen+Script&display=swap" rel="stylesheet" />
<link rel="stylesheet" as="style" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css" />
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
    font-family:'Pretendard Variable',Pretendard,'Noto Sans KR', -apple-system, BlinkMacSystemFont, system-ui, sans-serif;
    -webkit-font-smoothing:antialiased;
    padding-bottom:calc(28px + env(safe-area-inset-bottom));
  }
  a{color:inherit;text-decoration:none}
  .wrap{max-width:980px;margin:0 auto;padding:0 16px}
  /* 상단 바 */
  .topbar{position:sticky;top:0;z-index:40;backdrop-filter:blur(10px);
    background:rgba(251,247,236,.9);border-bottom:1px solid var(--line)}
  .topbar-in{display:flex;align-items:center;justify-content:space-between;gap:10px;
    max-width:980px;margin:0 auto;padding:10px 16px}
  .brand{display:flex;align-items:center;gap:9px;font-weight:900;letter-spacing:-.02em;font-size:15px}
  .brand img{width:30px;height:30px;border-radius:9px;object-fit:cover;border:1px solid var(--line)}
  .brand span small{display:block;font-size:10.5px;font-weight:600;color:var(--muted);letter-spacing:0}
  .btn-store{flex:0 0 auto;background:var(--green);color:#fff;font-size:12px;font-weight:800;
    padding:9px 13px;border-radius:11px;border:1px solid var(--green-dark);white-space:nowrap}
  /* 히어로 */
  .hero{padding:24px 0 4px}
  .kicker{display:inline-flex;align-items:center;gap:7px;font-size:11.5px;font-weight:800;
    letter-spacing:.04em;color:var(--green-dark);background:var(--green-soft);
    border:1px solid #C9E3D8;border-radius:999px;padding:6px 11px}
  .dot{width:7px;height:7px;border-radius:50%;background:var(--green);box-shadow:0 0 0 0 rgba(14,124,102,.5);
    animation:pulse 2.2s infinite}
  @keyframes pulse{0%{box-shadow:0 0 0 0 rgba(14,124,102,.45)}70%{box-shadow:0 0 0 9px rgba(14,124,102,0)}100%{box-shadow:0 0 0 0 rgba(14,124,102,0)}}
  h1{margin:13px 0 0;font-size:clamp(25px,6.8vw,38px);line-height:1.18;letter-spacing:-.035em;font-weight:900}
  h1 em{font-style:normal;position:relative;white-space:nowrap}
  h1 em::after{content:"";position:absolute;left:-2px;right:-2px;bottom:2px;height:9px;
    background:linear-gradient(90deg,rgba(232,168,59,.55),rgba(232,168,59,.22));z-index:-1;border-radius:3px}
  .lede{margin:10px 0 0;color:#4B4A44;font-size:14px;line-height:1.62;max-width:36em}
  /* 진행 표시 */
  .progress-wrap{position:sticky;top:52px;z-index:30;background:linear-gradient(180deg,rgba(251,247,236,.97),rgba(251,247,236,.86));
    padding:10px 0 8px;margin-top:16px;border-bottom:1px solid rgba(222,213,194,.7)}
  .progress{display:flex;align-items:center;gap:10px;max-width:980px;margin:0 auto;padding:0 16px}
  .steps{display:flex;align-items:center;gap:6px;flex:1;min-width:0}
  .seg{height:5px;border-radius:3px;background:#E7DFCD;flex:1;overflow:hidden}
  .seg i{display:block;height:100%;width:0;background:var(--green);border-radius:3px;transition:width .3s}
  .seg.on i{width:100%}
  .stepno{font-size:11.5px;font-weight:900;color:var(--green-dark);letter-spacing:.06em;white-space:nowrap}
  .crumb{font-size:11px;color:var(--muted);font-weight:700;overflow:hidden;text-overflow:ellipsis;
    white-space:nowrap;max-width:52%}
  /* 선택 카드 */
  .qhead{display:flex;align-items:baseline;gap:8px;margin:20px 0 10px}
  .qhead .q{font-size:11px;font-weight:900;letter-spacing:.14em;color:var(--stamp)}
  .qhead h2{margin:0;font-size:16px;letter-spacing:-.02em;font-weight:900}
  .grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
  @media(min-width:620px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
  @media(min-width:900px){.grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
  .pick{position:relative;text-align:left;cursor:pointer;background:var(--paper-2);
    border:1.5px solid var(--line);border-radius:16px;padding:14px 13px 14px;min-height:86px;
    display:flex;flex-direction:column;gap:6px;font-family:inherit;color:inherit;
    transition:transform .16s,border-color .16s,box-shadow .16s;overflow:hidden}
  .pick:hover{transform:translateY(-2px);border-color:#B9CDBF;box-shadow:0 10px 20px -16px rgba(30,35,32,.5)}
  .pick:active{transform:translateY(0)}
  .pick .emo{font-size:24px;line-height:1}
  .pick .tt{font-size:13.5px;font-weight:900;letter-spacing:-.02em;line-height:1.32}
  .pick .ss{font-size:11px;color:var(--muted);line-height:1.4;font-weight:500}
  .pick .people{margin-top:auto;align-self:flex-start;display:inline-flex;align-items:center;gap:5px;
    padding:5px 10px 5px 8px;border-radius:999px;background:#F2F8F4;border:1px solid #D5E7DD;
    color:#2F5C4B;font-size:11.5px;font-weight:600;line-height:1.25;letter-spacing:-.01em;
    white-space:nowrap;font-variant-numeric:tabular-nums;font-feature-settings:"tnum" 1;
    transition:background .16s,border-color .16s}
  .pick .people .em{font-size:11.5px;line-height:1;opacity:.9;transform:translateY(-.5px)}
  .pick .people .lb{letter-spacing:-.005em}
  .pick .people .dot{color:#A3BFB2;font-weight:400;margin:0 -1px;font-size:12px}
  .pick .people b{font-weight:700;color:var(--green-dark);letter-spacing:-.015em}
  .pick:hover .people{background:var(--green-soft);border-color:#C4DCCF}
  .pick .people.zero{color:#8C897E;background:#F6F3EA;border-color:#E6E0D1}
  .pick .people.zero .dot{color:#B3AE9F}
  .pick .people.zero b{color:#77746A}
  @media(max-width:520px){
    .pick .people{font-size:10.5px;padding:4px 8px 4px 7px;gap:4px}
    .pick .people .em{font-size:10px}
    .pick .people .dot{font-size:11px;margin:0 -2px}
  }
  @media(max-width:380px){
    .pick .people{font-size:10px;padding:3.5px 7px 3.5px 6px;gap:3px}
    .pick .people .em{font-size:9.5px}
  }
  .pick .n{font-size:10px;font-weight:800;color:#A7A294;letter-spacing:.02em}
  .arrow{position:absolute;right:11px;bottom:11px;color:#BEB6A2;font-size:13px}
  /* 처방전 */
  .rx{margin:22px 0 0;position:relative;background:var(--paper-2);border:1px solid var(--line);
    border-radius:6px 6px 20px 20px;box-shadow:var(--shadow);overflow:hidden}
  .rx::before{content:"";position:absolute;left:0;right:0;top:0;height:7px;
    background:repeating-linear-gradient(135deg,var(--green) 0 12px,#127E67 12px 24px)}
  .rx-head{padding:20px 18px 14px;border-bottom:2px dashed var(--line)}
  .rx-tag{font-size:10.5px;font-weight:900;letter-spacing:.18em;color:var(--green-dark)}
  .rx-no{font-size:10px;color:#9A968A;font-weight:700;letter-spacing:.04em;margin-top:3px}
  .rx-title{display:flex;align-items:center;gap:10px;margin-top:13px}
  .rx-title .emo{font-size:29px;line-height:1}
  .rx-title h3{margin:0;font-size:clamp(18px,5vw,23px);letter-spacing:-.03em;font-weight:900;line-height:1.26}
  .rx-title p{margin:3px 0 0;font-size:12px;color:var(--muted);font-weight:600}
  .rx-note{margin:13px 0 0;background:#FFF9EC;border:1px dashed #E4D3A5;border-radius:12px;
    padding:12px 14px 13px;font-family:'Nanum Pen Script', cursive;font-size:17px;line-height:1.6;
    color:#5B4A28}
  .rx-note b{font-family:'Noto Sans KR',sans-serif;font-size:11px;font-weight:900;color:#A9832F;
    letter-spacing:.1em;display:block;margin-bottom:2px}
  .rx-people{margin-top:14px;display:inline-flex;align-items:center;gap:6px;background:#F2F8F4;
    border:1px solid #CEE4D8;color:#2F6350;border-radius:999px;padding:6px 13px 6px 11px;
    font-size:12px;font-weight:600;letter-spacing:-.01em;font-variant-numeric:tabular-nums;
    font-feature-settings:"tnum" 1}
  .rx-people .em{font-size:12.5px;line-height:1;opacity:.9;transform:translateY(-.5px)}
  .rx-people .dot{color:#A3BFB2;font-weight:400;margin:0 -1px;font-size:13px}
  .rx-people b{font-weight:700;color:var(--green-dark);letter-spacing:-.015em}
  .rx-body{padding:8px 14px 4px}
  .rx-more{display:flex;align-items:center;gap:9px;padding:14px 18px 4px;color:#7A776C;
    font-size:11px;font-weight:700;letter-spacing:-.01em}
  .rx-more::before,.rx-more::after{content:"";flex:1;height:1px;background:var(--line)}
  .rx-again{display:flex;align-items:center;justify-content:center;gap:7px;width:100%;margin-top:14px;
    background:var(--green);border:1px solid var(--green-dark);color:#fff;border-radius:12px;
    padding:12px 14px;font-family:inherit;font-size:13px;font-weight:800;letter-spacing:-.02em;cursor:pointer;
    transition:background .15s,transform .12s}
  .rx-again:hover{background:var(--green-dark)}
  .rx-again:active{transform:scale(.985)}
  .rx-again span{font-size:14px;line-height:1}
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
  .rx-foot{border-top:2px dashed var(--line);padding:13px 18px 18px;background:
    linear-gradient(180deg,rgba(228,242,236,.3),rgba(228,242,236,.7))}
  .sign{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:11px;
    font-size:10.5px;color:var(--muted);font-weight:700}
  .sign .pen{font-family:'Nanum Pen Script',cursive;font-size:17px;color:#4A5B52}
  /* 버튼 */
  .nav{display:flex;gap:8px;margin-top:18px;flex-wrap:wrap}
  .btn{background:var(--paper-2);border:1.5px solid var(--line);border-radius:11px;padding:10px 14px;
    font-size:12px;font-weight:800;color:#4B4A44;cursor:pointer;font-family:inherit}
  .btn:hover{border-color:#B9CDBF;background:#fff}
  .btn.primary{background:var(--green);color:#fff;border-color:var(--green-dark)}
  .btn.primary:hover{background:var(--green-dark)}
  /* 하단 */
  .tail{margin:26px 0 0;display:grid;gap:10px}
  .cta{display:flex;align-items:center;justify-content:space-between;gap:12px;background:#1E2320;color:#fff;
    border-radius:16px;padding:16px 18px}
  .cta .t{font-size:11px;font-weight:800;color:#9EE0CB;letter-spacing:.08em}
  .cta .d{font-size:14px;font-weight:900;margin-top:3px;letter-spacing:-.02em}
  .small{display:flex;gap:8px;flex-wrap:wrap;font-size:11px;color:var(--muted);font-weight:600}
  .small a{background:var(--paper-2);border:1px solid var(--line);border-radius:9px;padding:7px 10px}
  .disclaimer{margin:16px 0 0;font-size:10.5px;line-height:1.7;color:#8A877C}
  .disclaimer b{color:#5F5D55}
  .empty{padding:26px 18px;text-align:center;color:var(--muted);font-size:13px}
  .fade{animation:fade .3s ease-out both}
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

<div class="progress-wrap" id="progressWrap" hidden>
  <div class="progress">
    <span class="stepno" id="stepNo">1 / 3</span>
    <div class="steps" aria-hidden="true">
      <span class="seg" id="seg1"><i></i></span>
      <span class="seg" id="seg2"><i></i></span>
      <span class="seg" id="seg3"><i></i></span>
    </div>
    <span class="crumb" id="crumb"></span>
  </div>
</div>

<main class="wrap">
  <section class="hero" id="hero">
    <span class="kicker"><i class="dot"></i>오늘의 추천 · __UPDATED__ KST</span>
    <h1>지금 제일 불편한 거,<br /><em>3단계로 좁혀</em> 처방해 드립니다</h1>
    <p class="lede">
      큰 결핍에서 시작해 <b>상황 → 해결 방식</b>까지 세 번만 고르면,
      그 자리에 딱 맞는 꿀템을 많게는 10개까지 넉넉하게 골라 드립니다.
    </p>
  </section>

  <section id="stage" aria-live="polite"></section>

  <div class="tail">
    <a class="cta" href="./store.html">
      <div>
        <div class="t">MORE GOODS</div>
        <div class="d">처방템 말고 더 둘러보기 — 전체 __PRODUCT_COUNT__개 상품관</div>
      </div>
      <span aria-hidden="true">→</span>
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
      처방은 상품 데이터를 바탕으로 자동 구성되며, 의학적 조언이 아닙니다.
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
  var stage = document.getElementById("stage");
  var stepNo = document.getElementById("stepNo");
  var crumb = document.getElementById("crumb");
  var progressWrap = document.getElementById("progressWrap");
  var segs = [document.getElementById("seg1"), document.getElementById("seg2"), document.getElementById("seg3")];
  var state = { l1: null, l2: null, l3: null };
  var counts = {};

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function won(v) {
    if (v == null || v === "") return "";
    return String(v).replace(/[^0-9]/g, "").replace(/\B(?=(\d{3})+(?!\d))/g, ",") + "원";
  }
  function catById(id) { return cats.filter(function (c) { return c.id === id; })[0]; }
  function groupById(c, id) { return (c.groups || []).filter(function (g) { return g.id === id; })[0]; }
  function leafById(g, id) { return (g.leaves || []).filter(function (l) { return l.id === id; })[0]; }

  function peopleLine(id, extra) {
    var c = catById(id);
    var n = c && c.signals ? c.signals : 0;
    return '<span class="people' + (extra ? " " + extra : "") + '">' +
      '<span class="em" aria-hidden="true">👥</span>' +
      '<span class="lb">나랑 비슷한 결핍</span>' +
      '<span class="dot" aria-hidden="true">·</span>' +
      '<b>' + n + '건</b></span>';
  }

  function renderProgress(step) {
    progressWrap.hidden = step < 1;
    stepNo.textContent = step + " / 3";
    segs.forEach(function (s, i) { s.classList.toggle("on", i < step); });
    var parts = [];
    if (state.l1 && step > 1) parts.push(catById(state.l1).title);
    if (state.l2 && step > 2) parts.push(groupById(catById(state.l1), state.l2).title);
    crumb.textContent = parts.join(" › ");
  }

  // ---------- 1단계 ----------
  function renderStep1() {
    state = { l1: null, l2: null, l3: null };
    document.getElementById("hero").hidden = false;
    renderProgress(1);
    stage.innerHTML =
      '<div class="qhead"><span class="q">STEP 1</span><h2>지금 제일 불편한 건 뭐예요?</h2></div>' +
      '<div class="grid" id="g1"></div>';
    document.getElementById("g1").innerHTML = cats.map(function (c) {
      return '<button class="pick" type="button" data-l1="' + esc(c.id) + '">' +
        '<span class="emo" aria-hidden="true">' + (c.emoji || "🩺") + '</span>' +
        '<span class="tt">' + esc(c.title) + '</span>' +
        '<span class="ss">' + esc(c.sub || "") + '</span>' +
        peopleLine(c.id) +
        '<span class="arrow" aria-hidden="true">›</span>' +
        '</button>';
    }).join("");
  }

  // ---------- 2단계 ----------
  function renderStep2() {
    var c = catById(state.l1);
    document.getElementById("hero").hidden = true;
    renderProgress(2);
    stage.innerHTML =
      '<div class="qhead"><span class="q">STEP 2</span><h2>' + esc(c.title) + ' — 어떤 상황이에요?</h2></div>' +
      '<div class="grid" id="g2"></div>' +
      '<div class="nav"><button class="btn" type="button" id="back1">← 이전 단계</button></div>';
    document.getElementById("g2").innerHTML = c.groups.map(function (g) {
      return '<button class="pick" type="button" data-l2="' + esc(g.id) + '">' +
        '<span class="emo" aria-hidden="true">' + (g.emoji || "•") + '</span>' +
        '<span class="tt">' + esc(g.title) + '</span>' +
        '<span class="arrow" aria-hidden="true">›</span>' +
        '</button>';
    }).join("");
    document.getElementById("back1").onclick = renderStep1;
  }

  // ---------- 3단계 ----------
  function renderStep3() {
    var c = catById(state.l1);
    var g = groupById(c, state.l2);
    renderProgress(3);
    stage.innerHTML =
      '<div class="qhead"><span class="q">STEP 3</span><h2>' + esc(g.title) + ' — 어떤 쪽이에요?</h2></div>' +
      '<div class="grid" id="g3"></div>' +
      '<div id="rxWrap"></div>' +
      '<div class="nav"><button class="btn" type="button" id="back2">← 이전 단계</button></div>';
    renderLeaves();
    document.getElementById("back2").onclick = renderStep2;
  }

  function renderLeaves() {
    var c = catById(state.l1);
    var g = groupById(c, state.l2);
    var box = document.getElementById("g3");
    box.innerHTML = g.leaves.map(function (lf) {
      var on = state.l3 === lf.id;
      return '<button class="pick" type="button" data-l3="' + esc(lf.id) + '"' +
        (on ? ' style="border-color:var(--green);background:#F3FAF6;box-shadow:0 0 0 3px rgba(14,124,102,.14)"' : '') + '>' +
        '<span class="emo" aria-hidden="true">' + (lf.emoji || "•") + '</span>' +
        '<span class="tt">' + esc(lf.title) + '</span>' +
        (on ? '<span class="arrow" style="color:var(--green)" aria-hidden="true">✓</span>' : '') +
        '</button>';
    }).join("");
  }

  // ---------- 처방전 ----------
  function itemHtml(it, n) {
    var img = it.g ? '<img src="' + esc(it.g) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.style.display=\'none\'" />' : "";
    var off = it.rate ? '<span class="off">' + it.rate + '% ↓</span>' : "";
    var orig = (it.o && it.rate) ? '<s>' + won(it.o) + '</s>' : "";
    var pop = (it.clicks && it.clicks > 0) ? '<span class="pop">방문자 클릭 ' + it.clicks + '</span>' : "";
    var u = String(it.u || "");
    var isCoupang = u.indexOf("coupang") > -1 || u.indexOf("coupa.ng") > -1;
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

  function renderRx() {
    var c = catById(state.l1);
    var g = groupById(c, state.l2);
    var lf = leafById(g, state.l3);
    var wrap = document.getElementById("rxWrap");
    if (!lf) { wrap.innerHTML = ""; return; }
    var stamp = PP.generated_at ? String(PP.generated_at).slice(0, 10).replace(/-/g, "") : "";
    wrap.innerHTML =
      '<article class="rx fade">' +
        '<div class="rx-head">' +
          '<div class="rx-tag">PRESCRIPTION · 결핍 처방전</div>' +
          '<div class="rx-no">NO. ' + esc(stamp) + '-' + esc(c.id).toUpperCase() + '-' +
             esc(lf.id).toUpperCase() + ' · 발행 ' + esc(PP.generated_label || "") + ' KST</div>' +
          '<div class="rx-title"><span class="emo" aria-hidden="true">' + (lf.emoji || c.emoji) + '</span>' +
            '<div><h3>' + esc(lf.title) + '</h3><p>' + esc(c.title) + ' › ' + esc(g.title) + '</p></div></div>' +
          '<div class="rx-note"><b>처방 노트</b>' + esc(c.why || "") + '</div>' +
          peopleLine(c.id, "rx-people") +
        '</div>' +
        '<div class="rx-body">' + lf.items.map(itemHtml).join("") + '</div>' +
        '<div class="rx-foot">' +
          '<button class="rx-again" type="button" id="rxAgain">' +
            '<span aria-hidden="true">🔄</span>다른 처방전 받기</button>' +
          '<div class="sign">' +
          '<span>위 처방은 상품 데이터를 바탕으로 자동 구성되었습니다.</span>' +
          '<span class="pen">Buying sense 🩺</span></div></div>' +
      '</article>';
    var again = document.getElementById("rxAgain");
    if (again) {
      again.onclick = function () {
        renderStep1();
        window.scrollTo({ top: 0, behavior: "smooth" });
      };
    }
    var y = wrap.getBoundingClientRect().top + window.pageYOffset - 96;
    window.scrollTo({ top: y, behavior: "smooth" });
  }

  // ---------- 이벤트 ----------
  stage.addEventListener("click", function (e) {
    var b1 = e.target.closest("[data-l1]");
    if (b1) {
      state.l1 = b1.getAttribute("data-l1");
      state.l2 = null; state.l3 = null;
      hit(state.l1);
      renderStep2();
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    var b2 = e.target.closest("[data-l2]");
    if (b2) {
      state.l2 = b2.getAttribute("data-l2");
      state.l3 = null;
      renderStep3();
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    var b3 = e.target.closest("[data-l3]");
    if (b3) {
      state.l3 = b3.getAttribute("data-l3");
      renderLeaves();
      renderRx();
    }
  });

  // ---------- 사람 수 집계 (abacus need_{id}) ----------
  var IS_ME = false;
  try {
    // ?me=1 로 처음 들어온 경우엔 아래 집계 스크립트가 플래그를 세팅하기 전이므로
    // 쿼리도 함께 본다(본인 클릭이 사람 수에 섞이지 않게).
    IS_ME = localStorage.getItem("sc_ignore_me") === "1" ||
            new URLSearchParams(location.search).get("me") === "1";
  } catch (e) {}
  var NS = "sweet-cucumber-shoping-v1";
  var GET = "https://abacus.jasoncameron.dev/get/" + NS + "/";
  var HIT = "https://abacus.jasoncameron.dev/hit/" + NS + "/";

  function hit(id) {
    if (IS_ME) return;
    fetch(HIT + "need_" + id, { mode: "no-cors", keepalive: true }).catch(function () {});
  }
  function loadCounts() {
    // 화면 숫자는 수집 데이터 건수(c.signals)를 쓴다.
    // 방문자 선택은 abacus need_{id} 에 조용히 쌓이기만 하고, 표시에는 쓰지 않는다.
  }

  if (!cats.length) {
    stage.innerHTML = '<div class="empty">처방 데이터를 준비 중입니다. 잠시 뒤 새로고침해 주세요.</div>';
    return;
  }
  renderStep1();
  loadCounts();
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
    // 상품 링크 클릭은 click 이벤트로만 집계한다(pointerdown 사용 안 함).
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
    updated = data.get("generated_label") or datetime.now(KST).strftime("%m월 %d일 %H:%M")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    html = (TEMPLATE
            .replace("__PP_JSON__", payload)
            .replace("__UPDATED__", updated)
            .replace("__PRODUCT_COUNT__", f"{product_count:,}"))

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)

    groups = sum(len(c["groups"]) for c in cats)
    leaves = sum(len(g["leaves"]) for c in cats for g in c["groups"])
    items = sum(len(l["items"]) for c in cats for g in c["groups"] for l in g["leaves"])
    print(f"need-finder.html: {len(html):,} chars · {len(cats)} 결핍 · {groups} 상황 · "
          f"{leaves} 세부 · {items} 상품")
    for c in cats:
        for g in c["groups"]:
            if len(g["leaves"]) < 2:
                print("[warn] 세부 단계 2개 미만:", c["title"], ">", g["title"])


if __name__ == "__main__":
    main()
