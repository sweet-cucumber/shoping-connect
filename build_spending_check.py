#!/usr/bin/env python3
"""지출 팩트폭격기(spending-check.html) 생성 스크립트.

data/products.json 1,187개 중 '습관 지출 대체템'으로 100% 납득되는 상품만 골라
카테고리별로 붙인다. 상품명·가격·이미지·제휴 링크는 products.json 에서 그대로 읽어
하드코딩된 가짜 수치가 없도록 한다.
"""
import json
import os
from datetime import datetime, timedelta, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
KST = timezone(timedelta(hours=9))
OUT = os.path.join(BASE, "spending-check.html")
DATA = os.path.join(BASE, "data", "products.json")

# 카테고리별 대체템: (products.json 인덱스, '왜 이게 대체템인지' 한 줄)
PICKS = {
    "delivery": [
        (32, "배달 튀김·구이를 기름 없이 집에서"),
        (58, "1인 전골·샤브샤브를 집에서"),
        (1043, "볶음·구이 한 끼는 프라이팬으로"),
        (192, "배달 국밥 대신 4,990원 사골탕"),
    ],
    "cafe": [
        (67, "집커피 담아 나가면 카페값은 0원"),
        (835, "드립백·스틱커피 물 끓일 때"),
        (1012, "스틱 100개입 = 카페 2~3잔 값"),
        (354, "원두 1kg로 홈카페 시작"),
    ],
    "laundry": [
        (37, "빨래방 건조 대신 실내 대형 건조"),
        (4, "건조까지 집에서 끝내는 미니건조기"),
        (54, "세탁소 맡기던 셔츠를 집에서"),
        (434, "세탁소 맡기던 니트 보풀을 집에서"),
        (1017, "세탁세제 100개입 한 통으로 한 학기"),
    ],
    "heating": [
        (338, "창문 틈으로 새는 바람부터 막기"),
        (230, "창문 단열시트 한 장으로"),
        (157, "방한 암막커튼으로 열 손실 줄이기"),
        (52, "보일러 대신 침대만 따뜻하게"),
        (849, "실내 온도 1도 낮추는 발열내복"),
    ],
}


def load():
    with open(DATA, encoding="utf-8") as f:
        raw = json.load(f)
    out = []
    missing = []
    for cat, picks in PICKS.items():
        for idx, why in picks:
            if idx >= len(raw):
                missing.append(idx)
                continue
            p = raw[idx]
            url = str(p.get("u", ""))
            if not url.startswith("http"):
                missing.append(idx)
                continue
            out.append({
                "i": int(p.get("i", idx)),
                "n": str(p.get("n", "")).strip(),
                "p": str(p.get("p", "")).strip(),
                "o": str(p.get("o", "")).strip(),
                "u": url,
                "g": str(p.get("g", "")).strip(),
                "why": why,
                "c": cat,
            })
    if missing:
        raise SystemExit("상품 인덱스 확인 필요: %s" % missing)
    return out, len(raw)


TEMPLATE = r"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <!-- PWA: 홈 화면 앱 설치 -->
  <link rel="manifest" href="./manifest.json" />
  <link rel="apple-touch-icon" href="./apple-touch-icon.png" sizes="180x180" />
  <link rel="icon" type="image/png" sizes="192x192" href="./icon-192.png" />
  <link rel="icon" type="image/png" sizes="512x512" href="./icon-512.png" />
  <meta name="theme-color" content="#FAF9F6" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="default" />
  <meta name="apple-mobile-web-app-title" content="Buying sense" />
  <script defer src="./pwa.js"></script>
  <title>지출 팩트폭격기 | 내 습관 지출 1년치 계산기 | Buying sense</title>
  <meta name="description" content="주 3회 배달, 하루 한 잔 커피… 무심코 쓰는 습관 지출이 1년이면 얼마인지 5초 만에 계산하고, 그 돈을 아끼는 대체템과 본전 회수 횟수까지 확인하세요." />
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {
      theme: {
        extend: {
          fontFamily: {
            sans: ['"Noto Sans KR"', 'sans-serif'],
          },
          colors: {
            cream: '#FAF9F6',
            naver: {
              DEFAULT: '#03C75A',
              dark: '#02B150',
              light: '#E8F9F0',
            },
            ink: {
              DEFAULT: '#18181B',
              muted: '#52525B',
              subtle: '#A1A1AA',
            }
          }
        }
      }
    };
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800;900&display=swap" rel="stylesheet" />
  <style>
    body { font-family: 'Noto Sans KR', sans-serif; background: #FAF9F6; color: #18181B; -webkit-font-smoothing: antialiased; }
    .num-tab { font-variant-numeric: tabular-nums; }
    @keyframes popNum { 0% { transform: scale(.97); opacity: .55; } 100% { transform: scale(1); opacity: 1; } }
    .pop { animation: popNum .28s ease-out; }
    input[type="range"] { -webkit-appearance: none; appearance: none; width: 100%; height: 28px; background: transparent; }
    input[type="range"]::-webkit-slider-runnable-track { height: 8px; border-radius: 999px; background: #E7E5E4; }
    input[type="range"]::-webkit-slider-thumb { -webkit-appearance: none; appearance: none; width: 24px; height: 24px; margin-top: -8px; border-radius: 999px; background: #F59E0B; border: 3px solid #fff; box-shadow: 0 1px 6px rgba(0,0,0,.25); }
    input[type="range"]::-moz-range-track { height: 8px; border-radius: 999px; background: #E7E5E4; }
    input[type="range"]::-moz-range-thumb { width: 22px; height: 22px; border-radius: 999px; background: #F59E0B; border: 3px solid #fff; }
    .clamp2 { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
    .cat-btn { transition: transform .12s ease, background-color .12s ease, color .12s ease; }
    .cat-btn:active { transform: scale(.97); }
  </style>
</head>
<body class="min-h-screen flex flex-col">

  <!-- 공정위 고지 -->
  <div class="bg-zinc-900 text-zinc-200 text-[11px] leading-relaxed py-2 px-4 text-center border-b border-zinc-800">
    본 페이지는 <strong class="text-white">네이버 쇼핑커넥트</strong> 및 <strong class="text-white">쿠팡 파트너스</strong> 활동의 일환으로, 추천 상품 링크를 통한 구매 시 일정액의 수수료를 제공받을 수 있습니다.
  </div>

  <header class="sticky top-0 z-30 bg-cream/95 backdrop-blur-md border-b border-stone-200/80">
    <div class="max-w-3xl mx-auto px-4 py-2.5 flex items-center justify-between gap-3">
      <a href="./index.html" class="flex items-center gap-2 min-w-0">
        <img src="./logo.png" alt="Buying sense" class="w-8 h-8 rounded-lg object-cover border border-stone-200" />
        <div class="min-w-0">
          <div class="text-sm font-extrabold tracking-tight text-zinc-900 leading-none">Buying sense</div>
          <div class="text-[10px] text-zinc-500 mt-0.5">지출 팩트폭격기</div>
        </div>
      </a>
      <a href="./store.html" class="shrink-0 px-3 py-1.5 rounded-xl bg-zinc-900 hover:bg-zinc-800 text-white text-[11px] font-extrabold transition">
        전체 상품관 →
      </a>
    </div>
  </header>

  <main class="max-w-3xl mx-auto w-full px-4 pt-5 pb-16 flex-1 space-y-4">

    <!-- 히어로 -->
    <section class="relative overflow-hidden rounded-3xl bg-zinc-900 text-white px-5 py-7 sm:px-7 sm:py-9 shadow-xl border border-zinc-800">
      <span aria-hidden="true" class="pointer-events-none absolute -right-6 -top-6 text-[120px] opacity-10 select-none">💸</span>
      <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-amber-400/15 border border-amber-300/30 text-[10px] font-extrabold tracking-widest text-amber-300">
        이거 살까 말까? · SPENDING REALITY CHECK
      </span>
      <h1 class="mt-3 text-[26px] sm:text-4xl font-black tracking-tight leading-tight">
        💸 지출 팩트폭격기
      </h1>
      <p class="mt-2.5 text-[13px] sm:text-base text-zinc-300 leading-relaxed">
        사고 싶은 게 있어서 망설여질 때, 먼저 <strong class="text-white font-extrabold">이미 쓰고 있는 돈</strong>부터 보자.<br class="hidden sm:block" />
        금액과 횟수만 고르면 1년 치가 바로 나옵니다.
      </p>
      <div class="mt-4 flex flex-wrap gap-1.5 text-[10px] sm:text-[11px] font-bold text-zinc-300">
        <span class="px-2.5 py-1 rounded-lg bg-white/10 border border-white/10">5초 계산</span>
        <span class="px-2.5 py-1 rounded-lg bg-white/10 border border-white/10">1년·10년 누적</span>
        <span class="px-2.5 py-1 rounded-lg bg-white/10 border border-white/10">본전 대체템</span>
      </div>
    </section>

    <!-- 입력 -->
    <section class="bg-white rounded-3xl border border-stone-200 shadow-sm p-5 sm:p-6 space-y-5">

      <div>
        <div class="flex items-baseline justify-between mb-2">
          <span class="text-sm font-extrabold text-zinc-900">뭐에 쓰고 있나</span>
          <span class="text-[11px] text-zinc-400">탭해서 고르기</span>
        </div>
        <div id="catBtns" class="grid grid-cols-4 gap-1.5"></div>
      </div>

      <div>
        <div class="flex items-baseline justify-between mb-2">
          <span id="amtLabel" class="text-sm font-extrabold text-zinc-900">한 번 시킬 때</span>
          <span id="amtHint" class="text-[11px] text-zinc-400">배달비 포함 금액</span>
        </div>
        <div id="amtBtns" class="flex flex-wrap gap-1.5"></div>
      </div>

      <div id="freqBox">
        <div class="flex items-baseline justify-between mb-1">
          <span id="freqLabel" class="text-sm font-extrabold text-zinc-900">얼마나 자주</span>
          <span id="freqValue" class="text-sm font-extrabold text-amber-600 num-tab">주 3회</span>
        </div>
        <input id="freq" type="range" min="1" max="7" step="1" value="3" aria-label="빈도" />
        <div class="flex justify-between text-[10px] text-zinc-400 mt-0.5 px-0.5">
          <span id="freqMin">주 1회</span><span id="freqMid">주 4회</span><span id="freqMax">매일</span>
        </div>
      </div>

      <div id="fixedNote" class="hidden text-[11px] text-zinc-500 bg-stone-50 border border-stone-200 rounded-xl px-3 py-2">
        매달 나가는 요금 기준으로 계산합니다.
      </div>
    </section>

    <!-- 결과 -->
    <section id="resultCard" class="rounded-3xl bg-zinc-900 text-white p-5 sm:p-7 shadow-xl border border-zinc-800">
      <div class="flex items-center justify-between gap-2">
        <span class="text-[10px] font-extrabold tracking-widest text-amber-300">1년 누적 지출</span>
        <span id="catTag" class="text-[11px] font-bold text-zinc-400 truncate">배달음식·배달비</span>
      </div>
      <div id="yearCost" class="mt-1 text-[34px] sm:text-5xl font-black tracking-tight num-tab leading-none">0원</div>
      <div id="monthLine" class="mt-2 text-[11px] sm:text-xs text-zinc-400 num-tab">한 달 0원 · 하루 0원꼴</div>

      <p id="punch" class="mt-4 text-[13px] sm:text-[15px] leading-relaxed text-amber-50"></p>

      <div class="mt-4 rounded-2xl bg-zinc-800/70 border border-amber-300/25 px-3.5 py-3">
        <div class="text-[10px] font-extrabold tracking-wide text-amber-300">아이폰 신형 155만 원 기준</div>
        <div id="iphoneBig" class="text-[15px] sm:text-base font-extrabold text-white mt-1 leading-snug">—</div>
        <div id="iphoneSub" class="text-[11px] sm:text-xs text-zinc-400 mt-0.5 leading-snug">—</div>
      </div>

      <div class="mt-4">
        <div class="flex items-baseline justify-between">
          <div class="text-[10px] font-bold tracking-wide text-zinc-500">그 돈이면</div>
          <div class="text-[9px] text-zinc-600">요즘 시세 기준</div>
        </div>
        <div id="equiv" class="grid grid-cols-2 gap-1.5 mt-1.5"></div>
      </div>

      <div id="tenLine" class="mt-4 pt-3.5 border-t border-zinc-800 text-[11px] sm:text-xs text-zinc-400 leading-relaxed"></div>

      <button id="shareBtn" type="button"
              class="mt-4 w-full inline-flex items-center justify-center gap-1.5 px-4 py-3 rounded-2xl bg-amber-400 hover:bg-amber-300 active:scale-[.99] text-zinc-900 text-sm font-extrabold transition">
        📤 내 지출 결과 공유하기
      </button>
    </section>

    <!-- 대체템 -->
    <section class="pt-1">
      <div class="flex items-end justify-between gap-3">
        <div class="min-w-0">
          <div class="text-[10px] font-extrabold tracking-widest text-amber-600">REPLACE &amp; SAVE</div>
          <h2 class="text-base sm:text-lg font-extrabold tracking-tight text-zinc-900 mt-0.5">이 습관 끊으면 본전 뽑는 대체템</h2>
          <p class="text-[11px] sm:text-xs text-zinc-500 mt-1 leading-relaxed">배지 = 상품 가격 ÷ 지금 한 번 지출(올림). <strong class="text-zinc-700">몇 번 참으면 본전</strong>인지 바로 보여요.</p>
        </div>
        <a href="./store.html" class="shrink-0 text-[11px] font-bold text-naver-dark bg-naver-light px-2.5 py-1.5 rounded-full">전체 상품 →</a>
      </div>
      <div id="items" class="mt-3 space-y-2.5"></div>
    </section>

    <!-- 다른 테마 -->
    <section class="grid grid-cols-2 gap-2.5 pt-2">
      <a href="./need-finder.html" class="rounded-2xl bg-white border border-stone-200 px-4 py-3.5 shadow-sm hover:bg-emerald-50/50 transition">
        <div class="text-[10px] font-extrabold text-emerald-700">DAILY CHECK</div>
        <div class="text-[13px] font-extrabold text-zinc-900 mt-0.5">🩺 결핍 처방전</div>
        <div class="text-[11px] text-zinc-500 mt-0.5">불편한 것 고르면 꿀템 처방</div>
      </a>
      <a href="./heating-calc.html" class="rounded-2xl bg-white border border-stone-200 px-4 py-3.5 shadow-sm hover:bg-stone-50 transition">
        <div class="text-[10px] font-extrabold text-naver-dark">FREE TOOL</div>
        <div class="text-[13px] font-extrabold text-zinc-900 mt-0.5">🔥 난방비 계산기</div>
        <div class="text-[11px] text-zinc-500 mt-0.5">겨울 자취방 예상 요금</div>
      </a>
    </section>
  </main>

  <footer class="border-t border-stone-200 bg-white px-4 py-8">
    <div class="max-w-3xl mx-auto space-y-2.5">
      <div class="flex items-center gap-2">
        <span class="font-bold text-zinc-900 text-sm">Buying sense</span>
        <span class="text-xs text-zinc-400">|</span>
        <span class="text-[11px] text-zinc-500">꿀템 큐레이션 스토어</span>
      </div>
      <p class="text-[11px] text-zinc-600 bg-cream border border-stone-200/80 rounded-lg px-3 py-2 inline-block leading-relaxed">
        ※ 본 페이지는 <strong>네이버 쇼핑커넥트</strong> 및 <strong>쿠팡 파트너스</strong> 활동의 일환으로, 링크를 통한 구매 시 일정액의 수수료를 제공받을 수 있습니다.
      </p>
      <p class="text-[10px] text-zinc-400 leading-relaxed">
        * 누적 지출은 입력한 금액 × 횟수로 단순 환산한 참고치이며, 실제 지출은 사람마다 다릅니다.<br />
        * 비교 금액은 아이폰 신형 155만 원 · 자취방 월세 45만 원(원룸 한 달) · 2026 최저시급 10,320원 · 오마카세 1인 15만 원 · 에어팟 프로 35.9만 원 · 국밥 한 그릇 1만 원을 기준으로 한 예시입니다.<br />
        * 상품 가격·재고·상세 스펙은 판매처 사정에 따라 변동될 수 있으니 최종 구매 전 상세페이지를 확인해 주세요.
      </p>
    </div>
  </footer>

  <script>
  (function () {
    var PRODUCTS = @@PRODUCTS@@;

    // 비교 기준 금액(아래 푸터에 기준 명시)
    var IPHONE = 1550000; // 아이폰 신형 기준가(아래 푸터에 기준 명시)

    var COMPS = [
      { emoji: "🏠", name: "자취방 월세", price: 450000, unit: "달치", hint: "원룸 한 달" },
      { emoji: "⏰", name: "알바", price: 10320, unit: "시간", hint: "2026 최저시급", day8: true },
      { emoji: "🍣", name: "오마카세", price: 150000, unit: "번", hint: "1인 코스" },
      { emoji: "🎧", name: "에어팟 프로", price: 359000, unit: "개", hint: "" },
      { emoji: "🍚", name: "국밥", price: 10000, unit: "그릇", hint: "한 그릇 1만 원" }
    ];

    var CATS = [
      {
        id: "delivery", emoji: "🛵", short: "배달", title: "배달음식·배달비",
        amtLabel: "한 번 시킬 때", amtHint: "배달비 포함 금액",
        amounts: [12000, 16000, 20000, 25000], unit: 18000,
        period: "week", min: 1, max: 7, count: 3,
        freqLabel: "얼마나 자주", freqTail: ["주 1회", "주 4회", "매일"],
        word: "배달",
        punch: function (c, y) {
          return "1년에 <b class='text-white'>" + c.ycount + "번</b> 시켰습니다. 남는 건 배달앱 등급뿐, 냉장고는 그대로 비어 있습니다.";
        }
      },
      {
        id: "cafe", emoji: "☕", short: "카페", title: "카페·커피",
        amtLabel: "한 잔 마실 때", amtHint: "아메리카노 기준",
        amounts: [3000, 4500, 6000, 8000], unit: 4500,
        period: "week", min: 1, max: 14, count: 5,
        freqLabel: "얼마나 자주", freqTail: ["주 1잔", "주 7잔", "하루 두 잔"],
        word: "카페",
        punch: function (c, y) {
          return "커피를 <b class='text-white'>" + c.ycount + "잔</b> 마셨습니다. 통장에 남은 건 없습니다.";
        }
      },
      {
        id: "laundry", emoji: "🧺", short: "빨래", title: "빨래방·세탁",
        amtLabel: "한 번 갈 때", amtHint: "세탁+건조 1회",
        amounts: [5000, 8000, 12000, 15000], unit: 8000,
        period: "month", min: 1, max: 12, count: 4,
        freqLabel: "한 달에", freqTail: ["월 1회", "월 6회", "월 12회"],
        word: "빨래방",
        punch: function (c, y) {
          return "빨래방에 <b class='text-white'>" + c.ycount + "번</b> 다녀갔습니다. 그 돈이면 집에 건조기가 하나 생깁니다.";
        }
      },
      {
        id: "heating", emoji: "⚡", short: "난방비", title: "겨울 난방비·전기세",
        amtLabel: "한 달 전기·가스 요금", amtHint: "1년 평균 월 요금",
        amounts: [80000, 120000, 180000, 250000], unit: 120000,
        period: "month", min: 1, max: 1, count: 1, fixed: true, dayBadge: true,
        fixedNote: "매달 나가는 전기·가스 요금(연평균) 기준으로 계산합니다.",
        freqLabel: "", freqTail: ["", "", ""],
        word: "난방비",
        punch: function (c, y) {
          return "겨울엔 이보다 더 나옵니다. <b class='text-white'>새는 틈 하나</b>가 1년 요금을 밀어 올립니다.";
        }
      }
    ];

    var state = { cat: CATS[0] };
    var last = 0;

    function byId(id) { return document.getElementById(id); }
    function fmt(n) {
      var sign = n < 0 ? "-" : "";
      var v = Math.abs(n);
      var s = String(Math.round(v * 10) / 10);
      var parts = s.split(".");
      parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",");
      return sign + parts.join(".");
    }
    function won(n) { return fmt(Math.round(n)) + "원"; }
    function manwon(n) {
      if (n >= 10000) {
        var m = n / 10000;
        return (m >= 100 ? Math.round(m) : Math.round(m * 10) / 10) + "만 원";
      }
      return won(n);
    }
    function amtLabel(v) {
      if (v >= 10000) {
        var m = v / 10000;
        return (m === Math.round(m) ? String(m) : String(Math.round(m * 10) / 10)) + "만";
      }
      return fmt(v) + "원";
    }
    function esc(s) {
      return String(s).replace(/[&<>"']/g, function (ch) {
        return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
      });
    }
    function priceNum(s) { return Number(String(s).replace(/[^0-9]/g, "")) || 0; }
    function isCoupang(u) { return /coupang|coupa\.ng/.test(u); }

    // 월/연 지출
    function monthly(c) {
      return c.period === "week" ? c.unit * c.count * 52 / 12 : c.unit * c.count;
    }
    function yearly(c) {
      return c.period === "week" ? c.unit * c.count * 52 : c.unit * c.count * 12;
    }
    function yearCount(c) {
      return c.period === "week" ? c.count * 52 : c.count * 12;
    }

    // ── 입력 UI ──────────────────────────────────────────────
    function renderCats() {
      byId("catBtns").innerHTML = CATS.map(function (c) {
        var on = c.id === state.cat.id;
        return '<button type="button" data-cat="' + c.id + '" aria-pressed="' + (on ? "true" : "false") + '" ' +
          'class="cat-btn flex flex-col items-center justify-center gap-0.5 py-2.5 rounded-xl border ' +
          (on ? "bg-zinc-900 border-zinc-900 text-white shadow-sm" : "bg-stone-50 border-stone-200 text-zinc-600") + '">' +
          '<span class="text-base leading-none">' + c.emoji + '</span>' +
          '<span class="text-[10px] font-extrabold leading-none mt-0.5">' + c.short + '</span>' +
          '</button>';
      }).join("");
    }

    function renderAmounts() {
      var c = state.cat;
      byId("amtLabel").textContent = c.amtLabel;
      byId("amtHint").textContent = c.amtHint;
      byId("amtBtns").innerHTML = c.amounts.map(function (v) {
        var on = v === c.unit;
        return '<button type="button" data-amt="' + v + '" aria-pressed="' + (on ? "true" : "false") + '" ' +
          'class="cat-btn px-3 py-2 rounded-xl border text-xs font-extrabold num-tab ' +
          (on ? "border-amber-500 bg-amber-50 text-amber-700" : "border-stone-200 bg-white text-zinc-600") + '">' +
          amtLabel(v) + "</button>";
      }).join("");
    }

    function renderFreq() {
      var c = state.cat;
      var box = byId("freqBox");
      var note = byId("fixedNote");
      if (c.fixed) {
        box.classList.add("hidden");
        note.classList.remove("hidden");
        note.textContent = c.fixedNote || "매달 나가는 요금 기준으로 계산합니다.";
        return;
      }
      box.classList.remove("hidden");
      note.classList.add("hidden");
      var slider = byId("freq");
      slider.min = c.min;
      slider.max = c.max;
      slider.value = c.count;
      byId("freqLabel").textContent = c.freqLabel;
      byId("freqValue").textContent = (c.period === "week" ? "주 " : "월 ") + c.count + (c.period === "week" ? "회" : "회");
      byId("freqMin").textContent = c.freqTail[0] || ((c.period === "week" ? "주 " : "월 ") + c.min + "회");
      byId("freqMid").textContent = c.freqTail[0] ? c.freqTail[1] : "";
      byId("freqMax").textContent = c.freqTail[2] || "";
    }

    // ── 결과 ────────────────────────────────────────────────
    function renderResult() {
      var c = state.cat;
      c.ycount = yearCount(c);
      var y = yearly(c);
      var m = monthly(c);
      var d = y / 365;

      byId("catTag").textContent = c.title;
      var yearEl = byId("yearCost");
      yearEl.textContent = won(y);
      yearEl.classList.remove("pop");
      void yearEl.offsetWidth;
      yearEl.classList.add("pop");

      byId("monthLine").textContent = "한 달 " + won(m) + " · 하루 " + won(d) + "꼴" +
        (c.fixed ? " · 매달" : " · 1년 " + c.ycount + "회");
      byId("punch").innerHTML = c.punch(c, y);

      // 아이폰 신형 메인 비교
      var r = y / IPHONE;
      var big, sub;
      if (r >= 1) {
        big = "아이폰 신형 " + (r >= 10 ? fmt(r) : fmt(Math.round(r * 10) / 10)) + "대 값";
        sub = (y - IPHONE >= 10000)
          ? "1대(" + won(IPHONE) + ") 사고도 " + manwon(y - IPHONE) + " 남습니다."
          : "딱 1대 값입니다. 남는 건 없습니다.";
      } else if (r >= 0.5) {
        big = "아이폰 신형 " + (Math.round(r * 10) / 10) + "대 값";
        sub = "1대 값의 " + Math.round(r * 100) + "% — 그 돈은 이미 사라졌습니다.";
      } else if (r >= 0.1) {
        big = "아이폰 신형 " + (Math.round(r * 10) / 10) + "대 값";
        sub = "1대 값의 " + Math.round(r * 100) + "% — 아이폰 반값도 안 됩니다.";
      } else {
        big = "아이폰 신형 0.1대도 안 되는 값";
        sub = "1대 값의 " + Math.max(1, Math.round(r * 100)) + "%입니다.";
      }
      byId("iphoneBig").textContent = big;
      byId("iphoneSub").textContent = sub;

      // 그 돈이면 (자취·알바·한 끼 감각)
      var tiles = [];
      COMPS.forEach(function (cp) {
        var n = Math.floor(y / cp.price);
        if (n >= 1 && tiles.length < 4) {
          var extra = "";
          if (cp.day8) extra = "하루 8시간 " + fmt(Math.ceil(n / 8)) + "일";
          else if (cp.hint) extra = cp.hint;
          tiles.push('<div class="rounded-xl bg-zinc-800/80 border border-zinc-700/60 px-3 py-2.5">' +
            '<div class="text-[10px] text-zinc-400 leading-none">' + cp.emoji + " " + cp.name + '</div>' +
            '<div class="text-lg font-extrabold text-white num-tab mt-1 leading-none">' + fmt(n) + '<span class="text-xs font-bold text-zinc-300">' + cp.unit + '</span></div>' +
            (extra ? '<div class="text-[9px] text-zinc-500 mt-1 leading-none">' + extra + '</div>' : '') +
            '</div>');
        }
      });
      if (!tiles.length) {
        tiles.push('<div class="rounded-xl bg-zinc-800/80 border border-zinc-700/60 px-3 py-2.5">' +
          '<div class="text-[10px] text-zinc-400 leading-none">🍚 국밥</div>' +
          '<div class="text-lg font-extrabold text-white num-tab mt-1 leading-none">0<span class="text-xs font-bold text-zinc-300">그릇</span></div></div>');
      }
      byId("equiv").innerHTML = tiles.join("");

      byId("tenLine").innerHTML = "같은 습관이 10년 이어지면 <b class='text-amber-300 num-tab'>" + won(y * 10) + "</b>" +
        " — 그동안 산 것 중 아직 기억나는 게 얼마나 될까요.";
      byId("tenLine").className = "mt-4 pt-3.5 border-t border-zinc-800 text-[11px] sm:text-xs text-zinc-400 leading-relaxed";

      renderItems();
    }

    // ── 대체템 ──────────────────────────────────────────────
    function badgeFor(price, c) {
      if (c.period === "week") {
        var n = Math.ceil(price / c.unit);
        if (n <= 1) return "한 번 참으면 본전";
        return c.word + " " + n + "번 참으면 본전";
      }
      var mm = c.unit * (c.fixed ? 1 : c.count);
      if (c.dayBadge) {
        var d = Math.ceil(price / (mm / 30));
        if (d <= 1) return "하루치 요금보다 쌈";
        return d + "일치 요금이면 본전";
      }
      var k = Math.ceil(price / mm);
      if (k <= 1) return "이번 달 지출보다 쌈";
      return k + "개월 지출이면 본전";
    }

    function renderItems() {
      var c = state.cat;
      var list = PRODUCTS.filter(function (p) { return p.c === c.id; });
      var html = list.map(function (p) {
        var price = priceNum(p.p);
        var orig = priceNum(p.o);
        var off = (orig > price && orig > 0) ? Math.round((orig - price) / orig * 100) : 0;
        var coupang = isCoupang(p.u);
        var img = p.g
          ? '<img src="' + esc(p.g) + '" alt="" loading="lazy" referrerpolicy="no-referrer" class="w-full h-full object-cover" onerror="this.style.display=\'none\'" />'
          : '<span class="text-2xl">🛍️</span>';
        return '<div class="flex gap-3 bg-white rounded-2xl border border-stone-200 p-3 shadow-sm">' +
          '<div class="w-[74px] h-[74px] shrink-0 rounded-xl bg-stone-100 overflow-hidden grid place-items-center">' + img + '</div>' +
          '<div class="min-w-0 flex-1">' +
            '<div class="flex items-center gap-1.5 flex-wrap">' +
              '<span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-amber-50 border border-amber-200 text-[10px] font-extrabold text-amber-700">🔁 ' + esc(badgeFor(price, c)) + '</span>' +
            '</div>' +
            '<div class="clamp2 text-[12.5px] font-bold leading-snug text-zinc-900 mt-1">' + esc(p.n) + '</div>' +
            '<div class="text-[11px] text-zinc-500 mt-0.5 leading-snug">' + esc(p.why) + '</div>' +
            '<div class="mt-1.5 flex items-end justify-between gap-2">' +
              '<div class="min-w-0">' +
                '<span class="text-[13px] font-extrabold text-zinc-900 num-tab">' + won(price) + '</span>' +
                (off ? ' <s class="text-[10px] text-zinc-400 num-tab">' + won(orig) + '</s>' +
                       ' <span class="text-[10px] font-extrabold text-rose-600">' + off + '%</span>' : '') +
              '</div>' +
              '<a href="' + esc(p.u) + '" target="_blank" rel="noopener sponsored nofollow" data-idx="' + esc(p.i) + '" ' +
                 'class="shrink-0 px-2.5 py-1.5 rounded-lg text-[11px] font-extrabold text-white ' +
                 (coupang ? 'bg-[#E52528] hover:bg-[#c81f22]' : 'bg-naver hover:bg-naver-dark') + ' transition">' +
                 (coupang ? "쿠팡에서 보기" : "최저가 보기") + ' ↗</a>' +
            '</div>' +
          '</div>' +
        '</div>';
      }).join("");
      byId("items").innerHTML = html;
    }

    // ── 공유 ────────────────────────────────────────────────
    function toast(msg) {
      var t = document.createElement("div");
      t.textContent = msg;
      t.style.cssText = "position:fixed;bottom:18px;left:50%;transform:translateX(-50%);background:#18181B;color:#fff;padding:10px 16px;border-radius:12px;font-size:12px;font-weight:700;z-index:99999;box-shadow:0 4px 14px rgba(0,0,0,.25)";
      document.body.appendChild(t);
      setTimeout(function () { t.remove(); }, 2600);
    }

    function shareUrl() {
      var c = state.cat;
      return location.origin + location.pathname + "?c=" + c.id + "&u=" + c.unit + "&n=" + c.count;
    }
    function shareText() {
      var c = state.cat;
      return "나 " + c.title + "에 1년 " + manwon(yearly(c)) + " 썼네 💸 지출 팩트폭격 결과 보기";
    }

    function copyText(payload) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(payload)
          .then(function () { toast("결과를 복사했어요. 붙여넣기 해보세요!"); })
          .catch(function () { legacyCopy(payload); });
      } else {
        legacyCopy(payload);
      }
    }

    byId("shareBtn").addEventListener("click", function () {
      var text = shareText();
      var url = shareUrl();
      var payload = text + "\n" + url;
      if (navigator.share) {
        navigator.share({ title: "지출 팩트폭격기 | Buying sense", text: text, url: url })
          .catch(function (err) {
            if (err && err.name === "AbortError") return;
            copyText(payload);
          });
        return;
      }
      copyText(payload);
    });

    function legacyCopy(payload) {
      try {
        var ta = document.createElement("textarea");
        ta.value = payload;
        ta.style.cssText = "position:fixed;top:-1000px;left:-1000px;opacity:0";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        ta.remove();
        toast("결과를 복사했어요. 붙여넣기 해보세요!");
      } catch (e) {
        toast("공유 링크: " + shareUrl());
      }
    }

    // ── 이벤트 ──────────────────────────────────────────────
    byId("catBtns").addEventListener("click", function (e) {
      var btn = e.target.closest("[data-cat]");
      if (!btn) return;
      var next = CATS.filter(function (c) { return c.id === btn.getAttribute("data-cat"); })[0];
      if (!next || next === state.cat) return;
      state.cat = next;
      renderCats();
      renderAmounts();
      renderFreq();
      renderResult();
    });

    byId("amtBtns").addEventListener("click", function (e) {
      var btn = e.target.closest("[data-amt]");
      if (!btn) return;
      state.cat.unit = Number(btn.getAttribute("data-amt"));
      renderAmounts();
      renderResult();
    });

    byId("freq").addEventListener("input", function () {
      var c = state.cat;
      c.count = Number(this.value);
      byId("freqValue").textContent = (c.period === "week" ? "주 " : "월 ") + c.count + "회";
      renderResult();
    });

    // 공유 링크로 들어온 경우 입력값 복원
    (function initFromQuery() {
      try {
        var qp = new URLSearchParams(location.search);
        var cid = qp.get("c");
        var cu = parseInt(qp.get("u"), 10);
        var cn = parseInt(qp.get("n"), 10);
        var target = CATS.filter(function (c) { return c.id === cid; })[0];
        if (!target) return;
        state.cat = target;
        if (!isNaN(cu) && cu >= 500 && cu <= 1000000) target.unit = cu;
        if (!isNaN(cn) && cn >= target.min && cn <= target.max) target.count = cn;
      } catch (e) {}
    })();

    renderCats();
    renderAmounts();
    renderFreq();
    renderResult();
  })();
  </script>

<!-- 방문·클릭 집계 (다른 테마 페이지와 같은 abacus 네임스페이스, ?me=1 본인 제외) -->
<script>
(function () {
  try {
    try {
      var qp = new URLSearchParams(location.search);
      if (qp.get("me") === "1") {
        localStorage.setItem("sc_ignore_me", "1");
        var t = document.createElement("div");
        t.textContent = "✅ 내 기기 방문·클릭 집계 제외 완료!";
        t.style.cssText = "position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:#03c75a;color:#fff;padding:10px 12px;border-radius:12px;font-size:12px;font-weight:700;z-index:99999;box-shadow:0 4px 14px rgba(0,0,0,.25)";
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
    if (!sessionStorage.getItem("sc_pv_spending_check_" + kst)) {
      sessionStorage.setItem("sc_pv_spending_check_" + kst, "1");
      ping("total_views");
      ping("views_spending_check");
      ping("day_" + kst);
      ping("day_" + kst + "_spending_check");
    }
    if (!localStorage.getItem("sc_uv_v1")) {
      localStorage.setItem("sc_uv_v1", "1");
      ping("unique_visitors");
    }
    var last = 0;
    // 상품 링크 클릭은 click 이벤트로만 집계한다(pointerdown 사용하지 않음 → 모바일 스크롤 오탐 방지).
    document.addEventListener("click", function (e) {
      var a = e.target && e.target.closest ? e.target.closest("a[data-idx]") : null;
      if (!a) return;
      var now = Date.now();
      if (now - last < 700) return;
      last = now;
      var idx = Number(a.getAttribute("data-idx"));
      ping("product_clicks");
      ping("clicks_" + kst);
      ping("clicks_page_spending_check");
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
    products, total = load()
    payload = json.dumps(products, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = TEMPLATE.replace("@@PRODUCTS@@", payload)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    cats = {}
    for p in products:
        cats[p["c"]] = cats.get(p["c"], 0) + 1
    print("spending-check.html:", f"{len(html):,} chars")
    print("products.json:", total, "개 중 대체템", len(products), "개", cats)


if __name__ == "__main__":
    main()
