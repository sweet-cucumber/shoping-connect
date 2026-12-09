# -*- coding: utf-8 -*-
"""치이카와(먼작귀) 굿즈 기획전 페이지 생성: products.json + 캐릭터/종류 태그 → chiikawa.html"""
import json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_PATH = os.path.join(BASE, 'data', 'products.json')
OUT_PATH = os.path.join(BASE, 'chiikawa.html')

CHARACTERS = [
    ('all', '전체'),
    ('chiikawa', '🐹 치이카와'),
    ('hachiware', '🐱 하치와레'),
    ('usagi', '🐰 우사기'),
    ('etc', '😈 모몽가·기타'),
]

KINDS = [
    ('all', '전체'),
    ('doll', '🧸 인형·피규어'),
    ('key', '🔑 키링·파우치'),
    ('stationery', '✏️ 문구·스티커'),
    ('home', '🏠 홈웨어·생활'),
]

# 기존 네이버 쇼핑커넥트 상품 6개(인덱스 → 캐릭터/종류)
LEGACY = {
    34: ('etc', 'doll'),
    42: ('usagi', 'home'),
    44: ('etc', 'doll'),
    45: ('chiikawa', 'doll'),
    51: ('chiikawa', 'key'),
    563: ('chiikawa', 'home'),
}

# 신규 쿠팡 파트너스 상품(인덱스 → 캐릭터/종류) 36개 + 2차 50개(1087~1136)
NEW = {
    1051: ('chiikawa', 'doll'),      # 카메라 라이트 피규어
    1052: ('chiikawa', 'doll'),      # 인어섬 세이렌 피규어 세트
    1053: ('hachiware', 'doll'),     # 크리스마스 리스 인형
    1054: ('chiikawa', 'doll'),      # 데스크탑 인형 세이렌
    1055: ('chiikawa', 'doll'),      # 빅사이즈 인형쿠션
    1056: ('chiikawa', 'doll'),      # 대두 말랑이
    1057: ('etc', 'doll'),           # 우산 피규어 5종
    1058: ('hachiware', 'doll'),     # 페이스체인지 피규어
    1059: ('etc', 'doll'),           # 마카롱 가챠 피규어
    1060: ('chiikawa', 'key'),       # 아크릴 키링
    1061: ('etc', 'key'),            # 입체 키링 3종 세트
    1062: ('chiikawa', 'key'),       # 3구 LED 키캡 키링
    1063: ('usagi', 'key'),          # 인형 키링 스트레스볼(우사기)
    1064: ('etc', 'key'),            # 플로킹 키링 3종세트
    1065: ('hachiware', 'key'),      # 투명 큐브 파우치 키링
    1066: ('chiikawa', 'key'),       # 소리나는 키링
    1067: ('usagi', 'key'),          # 토일렛 피규어 사운드 키링
    1068: ('chiikawa', 'key'),       # 필통 봉제 파우치
    1069: ('chiikawa', 'stationery'),  # 3D 입체 스티커
    1070: ('etc', 'stationery'),     # 3D 스티커 4종세트
    1071: ('etc', 'stationery'),     # Jtem 스티커 101장
    1072: ('chiikawa', 'stationery'),  # 500ea 롤스티커
    1073: ('chiikawa', 'stationery'),  # 스티커 미니북
    1074: ('chiikawa', 'stationery'),  # 스탬프
    1075: ('chiikawa', 'stationery'),  # 만년형 다이어리
    1076: ('chiikawa', 'stationery'),  # 미니 캘린더
    1077: ('chiikawa', 'stationery'),  # 미니 탁상달력
    1078: ('etc', 'home'),            # 털슬리퍼
    1079: ('chiikawa', 'home'),       # GOYES 털 슬리퍼
    1080: ('etc', 'home'),            # 넥워머
    1081: ('etc', 'home'),            # 털 귀마개
    1082: ('chiikawa', 'home'),       # 니트 손가락 장갑
    1083: ('chiikawa', 'home'),       # 논슬립 발매트
    1084: ('hachiware', 'home'),      # 무드등
    1085: ('etc', 'home'),            # 점보컵
    1086: ('hachiware', 'home'),      # 블루투스 스피커
    # ── 2차 +50 (2026.12.09) ──
    1087: ('etc', 'key'),           # 모몽가 인형 키링 꼬리
    1088: ('etc', 'key'),           # 베이비 릴패스 동전지갑 파우치 인형(카니)
    1089: ('etc', 'stationery'),    # 모몽가 스티커 54pcs
    1090: ('chiikawa', 'home'),     # 중목양말
    1091: ('etc', 'home'),          # 모몽가 데스크 장패드
    1092: ('etc', 'doll'),          # 모몽가 인형 10cm
    1093: ('etc', 'home'),          # 모몽가 무드등 LED
    1094: ('etc', 'key'),           # 3단콤보 아크릴 키링(모몬가)
    1095: ('chiikawa', 'home'),     # 맥세이프 카드지갑
    1096: ('etc', 'doll'),          # 모몽가 대형 봉제 인형 쿠션 68cm
    1097: ('etc', 'key'),           # 미니소 곰돌이 마스코트 인형 키링
    1098: ('chiikawa', 'key'),      # 스트링 에코백
    1099: ('chiikawa', 'key'),      # 자석 키링 + 스티커 100장
    1100: ('etc', 'doll'),          # GOYES 대형 봉제 인형 30cm
    1101: ('chiikawa', 'key'),      # 햄스터 날다람쥐 봉제 인형 키링
    1102: ('etc', 'key'),           # 로지도이 먼작귀 인형 키링
    1103: ('etc', 'doll'),          # GOYES 봉제 인형 30cm 네이비
    1104: ('chiikawa', 'key'),      # 인형 가방 키링 11cm 우비
    1105: ('chiikawa', 'doll'),     # GOYES 긴 베개 대형 봉제 인형
    1106: ('chiikawa', 'key'),      # 차이첸 극장판 귀염 키링
    1107: ('hachiware', 'doll'),    # 보들보들 16cm 인형
    1108: ('usagi', 'doll'),        # 우사치 롱쿠션
    1109: ('etc', 'key'),           # 우비 인형 키링
    1110: ('chiikawa', 'key'),      # 정품 인형키링 미니 가방고리
    1111: ('etc', 'key'),           # 스트레스볼 인형키링
    1112: ('etc', 'stationery'),    # 뜯어만들기
    1113: ('etc', 'stationery'),    # 다꾸 스티커 101매
    1114: ('etc', 'stationery'),    # Jtem 방수 스티커 75장
    1115: ('etc', 'stationery'),    # 대용량 밴드 100매
    1116: ('etc', 'stationery'),    # 다꾸 스티커 세트
    1117: ('etc', 'stationery'),    # 심리테스트
    1118: ('etc', 'key'),           # 꾸잉 키보드 키캡 키링
    1119: ('chiikawa', 'stationery'),  # 전사 스티커 2장
    1120: ('etc', 'stationery'),    # 씰스티커북
    1121: ('etc', 'stationery'),    # 종이접기
    1122: ('etc', 'stationery'),    # 목표달성 스티커 미니북
    1123: ('etc', 'home'),          # 차량용 장식 세트 6종
    1124: ('etc', 'doll'),          # 차이첸 미니어처 7종
    1125: ('chiikawa', 'doll'),     # 말랑이 70g
    1126: ('chiikawa', 'stationery'),  # 백장 낙서스티커
    1127: ('etc', 'home'),          # 세라믹 스프볼
    1128: ('hachiware', 'doll'),    # 대형 쿠션 하치와레
    1129: ('chiikawa', 'stationery'),  # 컬러링북 A5
    1130: ('etc', 'stationery'),    # 모모타로 스티커팩
    1131: ('hachiware', 'home'),    # 보냉가방
    1132: ('etc', 'home'),          # 핸드크림
    1133: ('etc', 'doll'),          # 랜덤박스 럭키박스
    1134: ('etc', 'stationery'),    # 12색 색연필
    1135: ('usagi', 'stationery'),  # 스티커 60장
    1136: ('chiikawa', 'doll'),     # 우산 피규어 정품
    # ── 3차 +50 (2026.12.09) ──
    1137: ('chiikawa', 'doll'),
    1138: ('hachiware', 'doll'),
    1139: ('hachiware', 'doll'),
    1140: ('etc', 'doll'),
    1141: ('usagi', 'doll'),
    1142: ('usagi', 'doll'),
    1143: ('usagi', 'doll'),
    1144: ('etc', 'doll'),
    1145: ('etc', 'stationery'),
    1146: ('usagi', 'doll'),
    1147: ('chiikawa', 'key'),
    1148: ('chiikawa', 'key'),
    1149: ('hachiware', 'key'),
    1150: ('hachiware', 'key'),
    1151: ('chiikawa', 'key'),
    1152: ('usagi', 'key'),
    1153: ('hachiware', 'key'),
    1154: ('chiikawa', 'key'),
    1155: ('chiikawa', 'key'),
    1156: ('hachiware', 'key'),
    1157: ('hachiware', 'key'),
    1158: ('etc', 'key'),
    1159: ('usagi', 'key'),
    1160: ('usagi', 'key'),
    1161: ('usagi', 'key'),
    1162: ('usagi', 'stationery'),
    1163: ('hachiware', 'stationery'),
    1164: ('etc', 'stationery'),
    1165: ('hachiware', 'stationery'),
    1166: ('usagi', 'stationery'),
    1167: ('chiikawa', 'stationery'),
    1168: ('chiikawa', 'stationery'),
    1169: ('chiikawa', 'stationery'),
    1170: ('etc', 'home'),
    1171: ('etc', 'home'),
    1172: ('hachiware', 'home'),
    1173: ('hachiware', 'home'),
    1174: ('etc', 'stationery'),
    1175: ('hachiware', 'home'),
    1176: ('hachiware', 'home'),
    1177: ('etc', 'home'),
    1178: ('chiikawa', 'home'),
    1179: ('chiikawa', 'home'),
    1180: ('chiikawa', 'home'),
    1181: ('hachiware', 'home'),
    1182: ('usagi', 'home'),
    1183: ('etc', 'home'),
    1184: ('chiikawa', 'home'),
    1185: ('hachiware', 'home'),
    1186: ('usagi', 'home'),
}


def to_int(v):
    s = re.sub(r'[^0-9]', '', str(v or ''))
    return int(s) if s else 0


def cta(url):
    u = str(url or '')
    if 'naver.me' in u:
        return '네이버 쇼핑에서 보기', '#03C75A'
    return '쿠팡에서 보기', '#E52528'


def build():
    raw = json.loads(open(PRODUCTS_PATH, encoding='utf-8').read())
    by_id = {p['i']: p for p in raw}
    items = []
    for idx, (char, kind) in {**LEGACY, **NEW}.items():
        p = by_id.get(idx)
        if not p:
            continue
        price = to_int(p.get('p'))
        orig = to_int(p.get('o'))
        disc = round((1 - price / orig) * 100) if orig > price > 0 else 0
        label, color = cta(p['u'])
        items.append({
            'i': p['i'],
            'n': p['n'],
            's': p.get('s') or '먼작귀',
            'p': price,
            'o': orig if orig > price else 0,
            'disc': disc,
            'u': p['u'],
            'g': p['g'],
            'c': char,
            'k': kind,
            'cta': label,
            'cc': color,
            'hit': 'coupang' if 'naver.me' not in str(p['u']) else 'naver',
        })

    counts = {c: sum(1 for x in items if x['c'] == c) for c, _ in CHARACTERS if c != 'all'}
    kcounts = {k: sum(1 for x in items if x['k'] == k) for k, _ in KINDS if k != 'all'}

    data_js = json.dumps(items, ensure_ascii=False, separators=(',', ':'))
    char_js = json.dumps([{'k': k, 'n': n} for k, n in CHARACTERS], ensure_ascii=False)
    kind_js = json.dumps([{'k': k, 'n': n} for k, n in KINDS], ensure_ascii=False)

    html = f"""<!DOCTYPE html>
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
  <title>🐹 치이카와(먼작귀) 굿즈 기획전 | Buying sense</title>
  <meta name="description" content="치이카와·하치와레·우사기·모몽가 굿즈를 인형·키링·문구·홈웨어로 모아 봤습니다. 종류별로 골라보세요." />
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap" rel="stylesheet" />
  <style>
    body {{ font-family: 'Noto Sans KR', sans-serif; background: #FFF9F5; color: #18181B; }}
    .line-clamp-2 {{ display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
    .chip {{ white-space: nowrap; }}
  </style>
</head>
<body class="min-h-screen flex flex-col">
  <div class="bg-zinc-900 text-zinc-300 text-[11px] py-2 px-4 text-center leading-relaxed">
    본 페이지는 네이버 쇼핑커넥트 및 쿠팡 파트너스 활동의 일환으로 판매 발생 시 일정액의 수수료를 제공받습니다.
  </div>

  <header class="bg-white/95 backdrop-blur border-b border-orange-100 sticky top-0 z-30">
    <div class="max-w-6xl mx-auto px-4 sm:px-6 py-3 flex items-center justify-between gap-3">
      <a href="./index.html" class="flex items-center gap-2 text-zinc-900 hover:opacity-80 transition shrink-0">
        <img src="./logo.png" alt="Buying sense" class="w-8 h-8 rounded-xl object-cover border border-stone-200" />
        <span class="text-xs sm:text-sm font-extrabold tracking-tight">← Buying sense 홈</span>
      </a>
      <a href="./gift-picker.html" class="px-3 py-1.5 rounded-full bg-emerald-700 hover:bg-emerald-800 text-white text-[11px] sm:text-xs font-extrabold transition shrink-0">
        🎁 선물 자판기 →
      </a>
    </div>
  </header>

  <section class="max-w-6xl mx-auto w-full px-4 sm:px-6 pt-5 pb-3">
    <div class="rounded-3xl bg-gradient-to-br from-orange-100 via-amber-50 to-rose-100 border border-orange-200/70 p-5 sm:p-7 shadow-sm">
      <div class="inline-block px-2.5 py-0.5 rounded-md bg-white/80 text-[11px] font-extrabold text-orange-700 mb-2">CHIIKAWA GOODS EXHIBITION</div>
      <h1 class="text-xl sm:text-3xl font-black tracking-tight text-zinc-900">🐹 치이카와(먼작귀) 굿즈 기획전</h1>
      <p class="text-xs sm:text-sm text-zinc-600 mt-1.5 leading-relaxed">
        치이카와·하치와레·우사기·모몽가·쿠리만쥬 굿즈를 인형·키링·문구·홈웨어로 모았습니다.<br class="hidden sm:block" />
        종류로 골라 담고, 할인율 높은 순으로도 볼 수 있어요.
      </p>
      <div class="flex flex-wrap items-center gap-2 mt-3">
        <span class="px-3 py-1 rounded-full bg-white text-zinc-900 text-[11px] sm:text-xs font-extrabold border border-orange-200">전체 <span id="totalCount">{len(items)}</span>개</span>
        <span class="px-3 py-1 rounded-full bg-orange-600 text-white text-[11px] sm:text-xs font-extrabold">50%↑ <span id="hotCount">{sum(1 for x in items if x['disc'] >= 50)}</span>개</span>
        <span class="px-3 py-1 rounded-full bg-white text-zinc-600 text-[11px] sm:text-xs font-bold border border-orange-200">쿠팡·네이버 최저가 링크</span>
      </div>
    </div>

    <a href="./chiikawa-game.html" class="mt-3 flex items-center justify-between gap-3 rounded-2xl bg-gradient-to-r from-pink-100 via-fuchsia-50 to-sky-100 hover:from-pink-200 hover:via-fuchsia-100 hover:to-sky-200 text-zinc-900 border border-pink-200 px-4 py-3.5 shadow-sm transition">
      <div>
        <div class="text-[11px] font-extrabold text-pink-600">MINI GAME · 5초 완결</div>
        <div class="text-sm font-bold mt-0.5">🕹️ 치이카와 굿즈뽑기</div>
        <div class="text-[11px] text-zinc-600 mt-0.5">집게로 오늘의 굿즈 뽑아보기</div>
      </div>
      <span class="shrink-0 px-3 py-2 rounded-xl bg-white text-pink-600 text-[11px] font-extrabold border border-pink-200">뽑기 →</span>
    </a>
  </section>

  <section class="max-w-6xl mx-auto w-full px-4 sm:px-6 pb-4">
    <div class="bg-white rounded-2xl border border-stone-200 p-4 shadow-sm space-y-3">
      <div>
        <div class="text-[11px] font-extrabold text-zinc-500 mb-1.5">종류</div>
        <div id="kindChips" class="flex flex-wrap gap-1.5"></div>
      </div>
      <div class="flex flex-col sm:flex-row sm:items-center gap-2 pt-1 border-t border-stone-100">
        <input id="qInput" type="search" oninput="render()" placeholder="상품명 검색..." class="w-full sm:w-64 px-3.5 py-2 rounded-xl bg-stone-50 border border-stone-200 text-xs font-medium placeholder-zinc-400 focus:outline-none focus:border-orange-300" />
        <div class="flex items-center gap-2 sm:ml-auto">
          <span id="resultCount" class="text-[11px] font-bold text-zinc-500"></span>
          <select id="sortSelect" onchange="render()" class="px-3 py-2 rounded-xl bg-stone-50 border border-stone-200 text-xs font-bold text-zinc-800 focus:outline-none">
            <option value="default">기본순</option>
            <option value="disc">높은 할인순</option>
            <option value="priceAsc">낮은 가격순</option>
            <option value="priceDesc">높은 가격순</option>
          </select>
        </div>
      </div>
    </div>
  </section>

  <main class="max-w-6xl mx-auto w-full px-4 sm:px-6 pb-12 flex-1">
    <div id="grid" class="grid grid-cols-2 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4"></div>
    <div id="empty" class="hidden text-center py-16 text-sm text-zinc-500">조건에 맞는 상품이 없습니다. 필터를 바꿔 보세요.</div>
  </main>

  <footer class="bg-white border-t border-stone-200">
    <div class="max-w-6xl mx-auto px-4 sm:px-6 py-7 space-y-3">
      <div class="flex flex-wrap items-center gap-2">
        <a href="./index.html" class="px-3 py-1.5 rounded-xl bg-stone-100 hover:bg-stone-200 text-[11px] font-bold text-zinc-700 transition">← Buying sense 홈</a>
        <a href="./chiikawa-game.html" class="px-3 py-1.5 rounded-xl bg-pink-50 hover:bg-pink-100 text-[11px] font-bold text-pink-700 transition">🕹️ 굿즈뽑기 게임</a>
        <a href="./gift-picker.html" class="px-3 py-1.5 rounded-xl bg-emerald-50 hover:bg-emerald-100 text-[11px] font-bold text-emerald-800 transition">🎁 선물 자판기</a>
        <a href="./hot-deals.html" class="px-3 py-1.5 rounded-xl bg-red-50 hover:bg-red-100 text-[11px] font-bold text-red-700 transition">🔥 50%↑ 반값 특가</a>
      </div>
      <p class="text-[11px] text-zinc-500 leading-relaxed">
        본 페이지는 네이버 쇼핑커넥트 및 쿠팡 파트너스 활동의 일환으로 판매 발생 시 일정액의 수수료를 제공받습니다.<br />
        상품 가격·재고·배송 조건은 판매처 사정에 따라 달라질 수 있으니, 구매 전 판매처 페이지에서 확인해 주세요.
      </p>
      <p class="text-[11px] text-zinc-400">© Buying sense · 치이카와 굿즈 기획전</p>
    </div>
  </footer>

  <script>
    const ITEMS = {data_js};
    const CHARACTERS = {char_js};
    const KINDS = {kind_js};
    const CHAR_LABEL = Object.fromEntries(CHARACTERS.map(c => [c.k, c.n]));
    const KIND_LABEL = Object.fromEntries(KINDS.map(c => [c.k, c.n]));
    let curKind = 'all';

    function fmt(n) {{ return Number(n || 0).toLocaleString('ko-KR'); }}
    function esc(s) {{
      return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    }}

    function chipRow(target, list, cur, onPick) {{
      const box = document.getElementById(target);
      box.innerHTML = list.map(c => {{
        const active = c.k === cur;
        const cnt = c.k === 'all' ? ITEMS.length : ITEMS.filter(x => x.k === c.k).length;
        const cls = active
          ? 'bg-orange-600 text-white border-orange-600'
          : 'bg-white text-zinc-700 border-stone-200 hover:border-orange-300';
        return `<button type="button" data-k="${{c.k}}" class="chip px-3 py-1.5 rounded-full border text-[11px] sm:text-xs font-bold transition ${{cls}}">${{esc(c.n)}} <span class="opacity-70">${{cnt}}</span></button>`;
      }}).join('');
      box.querySelectorAll('button').forEach(b => b.addEventListener('click', () => onPick(b.dataset.k)));
    }}

    function paintChips() {{
      chipRow('kindChips', KINDS, curKind, k => {{ curKind = k; paintChips(); render(); }});
    }}

    function render() {{
      const q = (document.getElementById('qInput').value || '').trim().toLowerCase();
      const sort = document.getElementById('sortSelect').value;
      let list = ITEMS.filter(x => (curKind === 'all' || x.k === curKind));
      if (q) list = list.filter(x => (x.n + ' ' + x.s).toLowerCase().includes(q));
      if (sort === 'disc') list = list.slice().sort((a,b) => b.disc - a.disc || a.p - b.p);
      else if (sort === 'priceAsc') list = list.slice().sort((a,b) => a.p - b.p);
      else if (sort === 'priceDesc') list = list.slice().sort((a,b) => b.p - a.p);

      document.getElementById('resultCount').textContent = list.length + '개 상품';
      const grid = document.getElementById('grid');
      const empty = document.getElementById('empty');
      if (!list.length) {{
        grid.innerHTML = '';
        empty.classList.remove('hidden');
        return;
      }}
      empty.classList.add('hidden');
      grid.innerHTML = list.map(d => {{
        const badge = d.disc >= 50
          ? `<span style="background:#dc2626;color:#ffffff;" class="absolute top-2.5 left-2.5 px-2 py-0.5 rounded-md text-[11px] font-extrabold shadow-sm">🔥 ${{d.disc}}% 할인</span>`
          : (d.disc > 0 ? `<span class="absolute top-2.5 left-2.5 px-2 py-0.5 rounded-md bg-white/95 text-rose-600 border border-rose-200 text-[11px] font-extrabold shadow-sm">${{d.disc}}% 할인</span>` : '');
        const orig = d.o ? `<div class="text-[11px] text-zinc-400 line-through">${{fmt(d.o)}}원</div>` : `<div class="text-[11px] text-zinc-400">&nbsp;</div>`;
        return `
        <article class="bg-white rounded-2xl border border-stone-200 overflow-hidden shadow-sm hover:shadow-md transition flex flex-col">
          <a href="${{esc(d.u)}}" data-pi="${{d.i}}" target="_blank" rel="noopener" class="relative block w-full aspect-square bg-stone-100 overflow-hidden">
            <img src="${{esc(d.g)}}" alt="${{esc(d.n)}}" loading="lazy" class="w-full h-full object-cover" />
            ${{badge}}
          </a>
          <div class="p-3 sm:p-4 flex-1 flex flex-col justify-between gap-2.5">
            <div>
              <div class="flex items-center gap-1 text-[10px] font-bold text-zinc-500 mb-1">
                <span class="px-1.5 py-0.5 rounded bg-stone-100 text-zinc-600">${{esc(KIND_LABEL[d.k] || '')}}</span>
              </div>
              <h2 class="text-[12.5px] sm:text-sm font-bold text-zinc-900 line-clamp-2 leading-snug">${{esc(d.n)}}</h2>
            </div>
            <div>
              <div class="flex items-end justify-between gap-2">
                <div>
                  ${{orig}}
                  <div class="text-base sm:text-lg font-black text-zinc-900">${{fmt(d.p)}}원</div>
                </div>
              </div>
              <a href="${{esc(d.u)}}" data-pi="${{d.i}}" target="_blank" rel="noopener" style="background:${{d.cc}};" class="mt-2 block text-center px-3 py-2 rounded-xl text-white text-[11px] sm:text-xs font-extrabold hover:opacity-90 transition">
                ${{esc(d.cta)}} →
              </a>
            </div>
          </div>
        </article>`;
      }}).join('');
    }}

    paintChips();
    render();
  </script>

  <script>
  (function(){{
    try {{
      try {{
        var qp = new URLSearchParams(location.search);
        if (qp.get("me") === "1") {{
          localStorage.setItem("sc_ignore_me", "1");
          var t = document.createElement("div");
          t.textContent = "✅ 내 기기 방문·클릭 집계 제외 완료!";
          t.style.cssText = "position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:#03c75a;color:#fff;padding:10px 16px;border-radius:12px;font-size:13px;font-weight:700;z-index:99999;box-shadow:0 4px 14px rgba(0,0,0,.25)";
          document.body.appendChild(t);
          setTimeout(function(){{ t.remove(); }}, 3500);
        }} else if (qp.get("me") === "0") {{
          localStorage.removeItem("sc_ignore_me");
        }}
        if (localStorage.getItem("sc_ignore_me") === "1") return;
      }} catch (e) {{}}
      var NS = "sweet-cucumber-shoping-v1";
      var BASE = "https://abacus.jasoncameron.dev/hit/" + NS + "/";
      var kst = new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10);
      function ping(k) {{ fetch(BASE + k, {{ mode: "no-cors", keepalive: true }}).catch(function(){{}}); }}
      if (!sessionStorage.getItem("sc_pv_chiikawa_" + kst)) {{
        sessionStorage.setItem("sc_pv_chiikawa_" + kst, "1");
        ping("total_views");
        ping("views_chiikawa");
        ping("day_" + kst);
        ping("day_" + kst + "_chiikawa");
      }}
      if (!localStorage.getItem("sc_uv_v1")) {{
        localStorage.setItem("sc_uv_v1", "1");
        ping("unique_visitors");
      }}
      var _lastHit = 0;
      function _hit(e) {{
        var a = e.target && e.target.closest ? e.target.closest("a") : null;
        if (a && a.href && (a.href.indexOf("naver.me") !== -1 || a.href.indexOf("coupa.ng") !== -1 || a.href.indexOf("link.coupang.com") !== -1)) {{
          var now = Date.now();
          if (now - _lastHit < 700) return;
          _lastHit = now;
          ping("product_clicks");
          ping("clicks_" + kst);
          ping("clicks_page_chiikawa");
          var pi2 = a.getAttribute("data-pi");
          if (pi2 !== null && pi2 !== "") {{
            ping("prod_" + pi2);
            var pn2 = Number(pi2);
            if (isFinite(pn2)) ping("grp_" + Math.floor(pn2 / 32));
          }}
        }}
      }}
      document.addEventListener("click", _hit, true);
    }} catch (e) {{}}
  }})();
  </script>
</body>
</html>
"""
    open(OUT_PATH, 'w', encoding='utf-8').write(html)
    print(f"Generated chiikawa.html with {len(items)} items")
    print('char counts:', counts)
    print('kind counts:', kcounts)


if __name__ == '__main__':
    build()
