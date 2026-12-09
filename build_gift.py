import json, re

products = json.load(open("work/selectnote/data/products.json", encoding="utf-8"))

def parse_price(pstr):
    digits = re.sub(r"[^0-9]", "", str(pstr or ""))
    return int(digits) if digits else 0

def classify_gift_tags(name, cat):
    tags = []
    # 💙 남친
    if any(k in name for k in ["스킨","로션","올인원","향수","퍼퓸","디퓨저","키보드","마우스","모니터","스피커","보조배터리","충전","에어팟","백팩","모자","위스키","언더락","술잔","마사지건","안마기","초콜릿","쿠키","텀블러"]):
        if not any(f in name for f in ["립밤","쿠션","아이섀도우","마스카라","블러셔","파운데이션","틴트"]):
            tags.append("bf")
    # 💖 여친 (화장품·향기·귀여운 소품·인형 위주, 전자기기 제외)
    if any(k in name for k in ["향수","퍼퓸","디퓨저","핸드크림","립밤","크림","세럼","쿠션","틴트","블러셔","마스크팩","선크림","무드등","거울","초콜릿","쿠키","와인","치이카와","우사기","모몽가","인형"]):
        if not any(tech in name for tech in ["에어팟","키보드","마우스","보조배터리","충전","모니터","스피커","에어프라이어","청소기","제거기","살균","가습기","제습기","선풍기","무선"]):
            tags.append("gf")
    # 👯 찐친
    if any(k in name for k in ["술잔","변색","언더락","치이카와","우사기","모몽가","인형","가습기","무드등","텀블러","보조배터리","마라탕","닭꼬치","곱창","과메기","초콜릿","쿠키","스피커","마사지건","안마기"]):
        tags.append("friend")
    # 💐 부모님
    if any(k in name for k in ["한우","감귤","귤","사과","장어","연어","홍게","곰탕","유산균","영양제","마사지건","안마기","탄소매트","전기매트","이불","가습기","공기청정","화분","다육","선인장","프라이팬","냄비","신발살균"]):
        tags.append("parents")
    # 👦 아들
    if any(k in name for k in ["키보드","마우스","스피커","보조배터리","충전","에어팟","그립톡","백팩","가방","모자","양말","슬리퍼","초콜릿","쿠키","과자","텀블러","덤벨","악력기","스킨","로션","감귤","귤"]):
        if not any(f in name for f in ["립밤","쿠션","틴트"]):
            tags.append("son")
    # 👧 딸
    if any(k in name for k in ["치이카와","우사기","모몽가","인형","립밤","핸드크림","향수","퍼퓸","디퓨저","무드등","거울","초콜릿","쿠키","과자","텀블러","백팩","가방","모자","양말","슬리퍼","에어팟","그립톡","감귤","귤"]):
        tags.append("daughter")
    # 🏡 남편
    if any(k in name for k in ["스킨","로션","올인원","향수","위스키","언더락","술잔","마사지건","안마기","모니터","키보드","마우스","스피커","보조배터리","에어프라이어","한우","족발","탄소매트","커피"]):
        if not any(f in name for f in ["립밤","쿠션","틴트"]):
            tags.append("husband")
    # 🌷 부인
    if any(k in name for k in ["크림","세럼","핸드크림","립밤","쿠션","향수","디퓨저","에어프라이어","청소기","탄소매트","차렵이불","이불","가습기","마사지건","안마기","거울","무드등","커피","텀블러","와인","화분","다육"]):
        tags.append("wife")
    # 💼 회사 동료
    if any(k in name for k in ["텀블러","가습기","핸드크림","립밤","디퓨저","커피","쿠키","초콜릿","거치대","충전","그립톡","마우스","키보드","스피커","마사지"]):
        tags.append("coworker")
    # 😈 웬수
    if any(k in name for k in ["코털","액막이","탈모","보풀제거기","주방세제","세제","악력기","치이카와","변색","마라탕","과메기","계란","구운란","양말","슬리퍼","에기","지그"]):
        tags.append("enemy")
    if not tags:
        tags.append("friend")
    return tags

gift_items = []
for p in products:
    price_num = parse_price(p.get("p"))
    if price_num <= 0:
        continue
    # Exclude obviously un-giftable heavy/chore items like food waste disposer / detergent bulk if not funny
    n = p["n"]
    if any(bad in n for bad in ["음식물처리기", "음식물 처리기", "주방세제리필", "변기", "배수구"]):
        continue
    orig_num = parse_price(p.get("o"))
    d_val = round((1 - price_num / orig_num) * 100) if orig_num > price_num > 0 else 0
    gift_items.append({
        "n": n,
        "s": p.get("s", ""),
        "p": f"{price_num:,}원",
        "pn": price_num,
        "d": d_val,
        "u": p["u"],
        "i": p.get("g", ""),
        "pi": p["i"],
        "t": classify_gift_tags(n, ""),
    })

html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <!-- PWA: 홈 화면 앱 설치 -->
  <link rel="manifest" href="./manifest.json" />
  <link rel="apple-touch-icon" href="./apple-touch-icon.png" sizes="180x180" />
  <link rel="icon" type="image/png" sizes="192x192" href="./icon-192.png" />
  <link rel="icon" type="image/png" sizes="512x512" href="./icon-512.png" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="default" />
  <meta name="apple-mobile-web-app-title" content="Buying sense" />
  <script defer src="./pwa.js"></script>
  <meta name="theme-color" content="#070a0f" />
  <title>연말·크리스마스 선물 자판기 | Buying sense</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    html {{ background: #070a0f; min-height: 100%; overscroll-behavior-y: none; }}
    body {{ background: radial-gradient(circle at top, #1a2e25 0%, #0b1116 55%, #070a0f 100%) #070a0f; min-height: 100dvh; color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Pretendard", sans-serif; }}
    .chip-active {{ background: #ef4444 !important; color: #fff !important; border-color: #ef4444 !important; font-weight: 700; }}
    @keyframes gachaShake {{
      0%, 100% {{ transform: translate(0, 0) rotate(0deg); }}
      15% {{ transform: translate(-6px, -4px) rotate(-4deg); }}
      30% {{ transform: translate(6px, 3px) rotate(4deg); }}
      45% {{ transform: translate(-5px, 4px) rotate(-3deg); }}
      60% {{ transform: translate(5px, -3px) rotate(3deg); }}
      75% {{ transform: translate(-4px, 2px) rotate(-2deg); }}
    }}
    @keyframes ballBounce {{
      0%, 100% {{ transform: translateY(0) scale(1); }}
      50% {{ transform: translateY(-22px) scale(1.12); }}
    }}
    @keyframes popIn {{
      0% {{ opacity: 0; transform: translateY(22px) scale(0.86); }}
      70% {{ opacity: 1; transform: translateY(-4px) scale(1.03); }}
      100% {{ opacity: 1; transform: translateY(0) scale(1); }}
    }}
    .gacha-shaking {{ animation: gachaShake 0.38s infinite; }}
    .ball-1 {{ animation: ballBounce 0.42s infinite ease-in-out; }}
    .ball-2 {{ animation: ballBounce 0.36s 0.1s infinite ease-in-out; }}
    .ball-3 {{ animation: ballBounce 0.45s 0.2s infinite ease-in-out; }}
    .pop-card {{ animation: popIn 0.45s cubic-bezier(.22,1.28,.36,1) both; }}
  </style>
</head>
<body class="min-h-screen pb-16">
  <div class="bg-slate-950/90 border-b border-slate-800 px-4 py-2 text-[11px] text-slate-400 text-center">
    본 페이지는 네이버 쇼핑커넥트 및 쿠팡 파트너스 활동의 일환으로 판매 발생 시 일정액의 수수료를 제공받습니다.
  </div>

  <header class="max-w-3xl mx-auto px-4 pt-5 pb-3 flex items-center justify-between">
    <a href="index.html" class="text-xs text-emerald-300 hover:underline font-semibold">← Buying sense 홈</a>
    <a href="lol-test.html" class="text-xs text-amber-300 hover:underline font-semibold">⚔️ 롤 소비 MBTI →</a>
  </header>

  <main class="max-w-3xl mx-auto px-4">
    <section class="rounded-2xl bg-gradient-to-br from-emerald-950/80 via-slate-900 to-rose-950/70 border border-emerald-500/30 p-5 sm:p-6 shadow-xl mb-5 text-center">
      <div class="inline-block px-3 py-1 rounded-full bg-rose-500/20 border border-rose-400/40 text-rose-200 text-xs font-bold mb-2">
        🎄 2026 연말 · 크리스마스 
      </div>
      <h1 class="text-2xl sm:text-3xl font-extrabold tracking-tight text-white mb-2">
        🎁 센스 있는 선물 자판기
      </h1>
      <p class="text-xs sm:text-sm text-slate-300 mb-4">
        예산이랑 상대만 고르면 <span class="text-amber-300 font-bold">{len(gift_items)}개</span> 실제 특가템 중에서 딱 3개 뽑아 드림!
      </p>

      <div class="text-left space-y-3 mb-5">
        <div>
          <div class="text-xs font-bold text-emerald-300 mb-1.5">1. 예산 고르기</div>
          <div id="budgetBtns" class="grid grid-cols-2 sm:grid-cols-4 gap-2">
            <button data-b="under20" class="b-btn chip-active px-3 py-2 rounded-xl border border-slate-700 bg-slate-900/80 text-xs">💸 1만 원대 이하</button>
            <button data-b="20to40" class="b-btn px-3 py-2 rounded-xl border border-slate-700 bg-slate-900/80 text-xs">🎁 2~3만 원대</button>
            <button data-b="40to70" class="b-btn px-3 py-2 rounded-xl border border-slate-700 bg-slate-900/80 text-xs">✨ 4~6만 원대</button>
            <button data-b="over70" class="b-btn px-3 py-2 rounded-xl border border-slate-700 bg-slate-900/80 text-xs">💎 7만 원 이상</button>
          </div>
        </div>
        <div>
          <div class="text-xs font-bold text-emerald-300 mb-1.5">2. 누구한테 줄 선물?</div>
          <div id="tagBtns" class="flex flex-wrap gap-1.5">
            <button data-t="all" class="t-btn chip-active px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">전체 추천</button>
            <button data-t="bf" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">💙 남친</button>
            <button data-t="gf" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">💖 여친</button>
            <button data-t="friend" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">👯 찐친</button>
            <button data-t="parents" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">💐 부모님</button>
            <button data-t="son" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">👦 아들</button>
            <button data-t="daughter" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">👧 딸</button>
            <button data-t="husband" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">🏡 남편</button>
            <button data-t="wife" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">🌷 부인</button>
            <button data-t="coworker" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">💼 회사 동료</button>
            <button data-t="enemy" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">😈 웬수</button>
          </div>
        </div>
      </div>

      <div class="flex flex-col sm:flex-row items-center justify-center gap-2.5">
        <button id="spinBtn" class="w-full sm:w-auto px-8 py-3.5 rounded-2xl bg-gradient-to-r from-rose-500 to-amber-500 text-white font-extrabold text-base shadow-lg active:scale-95 transition">
          🎰 선물 3개 뽑기!
        </button>
        <button id="shareBtn" class="w-full sm:w-auto px-5 py-3.5 rounded-2xl bg-slate-800 hover:bg-slate-700 border border-slate-600 text-slate-100 font-bold text-sm active:scale-95 transition">
          🔗 링크 공유하기
        </button>
      </div>
    </section>

    <section class="mb-7">
      <div class="flex items-center justify-between mb-2.5">
        <h2 class="text-sm font-bold text-amber-300">✨ 오늘의 자판기 픽 TOP 3</h2>
        <span id="poolCount" class="text-xs text-slate-400"></span>
      </div>

      <div id="gachaBox" class="hidden rounded-2xl bg-gradient-to-b from-slate-900 to-slate-950 border-2 border-amber-400/50 p-6 mb-4 text-center shadow-2xl">
        <div id="gachaMachine" class="inline-flex flex-col items-center gacha-shaking">
          <div class="w-40 h-32 rounded-t-full bg-gradient-to-b from-sky-200/20 to-slate-800/40 border-4 border-rose-500 flex items-end justify-center gap-2 pb-3 px-3 relative overflow-hidden">
            <span class="text-3xl ball-1">🎁</span>
            <span class="text-3xl ball-2">🎄</span>
            <span class="text-3xl ball-3">🎀</span>
          </div>
          <div class="w-44 h-14 rounded-b-2xl bg-gradient-to-r from-rose-600 to-red-700 border-2 border-amber-300 flex items-center justify-center shadow-lg">
            <div class="w-12 h-7 rounded-md bg-slate-950 border border-amber-400/60 flex items-center justify-center text-xs font-extrabold text-amber-300">
              SPIN
            </div>
          </div>
        </div>
        <div id="gachaMsg" class="mt-4 text-sm font-extrabold text-amber-300 animate-pulse">
          선물 캡슐 굴리는 중...
        </div>
      </div>

      <div id="pickedGrid" class="grid grid-cols-1 sm:grid-cols-3 gap-3"></div>
    </section>


  </main>

  <script>
    const ITEMS = {json.dumps(gift_items, ensure_ascii=False)};
    let curBudget = "under20";
    let curTag = "all";

    function matchBudget(pn) {{
      if (curBudget === "under20") return pn < 20000;
      if (curBudget === "20to40") return pn >= 20000 && pn < 40000;
      if (curBudget === "40to70") return pn >= 40000 && pn < 70000;
      return pn >= 70000;
    }}

    function getFiltered() {{
      return ITEMS.filter(x => matchBudget(x.pn) && (curTag === "all" || x.t.includes(curTag)));
    }}

    function cardHtml(x, big=false) {{
      const badge = x.d >= 50
        ? `<span style="background:#dc2626;color:#fff;" class="px-1.5 py-0.5 rounded text-[10px] font-bold">🔥 ${{x.d}}%</span>`
        : (x.d > 0 ? `<span class="px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 text-[10px] font-bold">${{x.d}}%</span>` : "");
      return `
        <a href="${{x.u}}" data-pi="${{x.pi}}" target="_blank" rel="noopener" onclick="trackGiftClick(this)"
           class="flex flex-col rounded-xl bg-slate-900/90 border border-slate-800 hover:border-rose-400/50 overflow-hidden transition">
          <div class="aspect-square bg-slate-800 overflow-hidden">
            <img src="${{x.i}}" alt="" referrerpolicy="no-referrer" loading="lazy" class="w-full h-full object-cover" />
          </div>
          <div class="p-3 flex-1 flex flex-col justify-between gap-1.5">
            <div>
              <div class="text-[11px] text-slate-400 truncate">${{x.s}}</div>
              <div class="text-xs font-bold text-white line-clamp-2 leading-snug mt-0.5">${{x.n}}</div>
            </div>
            <div class="flex items-center justify-between pt-1">
              <span class="text-sm font-extrabold text-amber-300">${{x.p}}</span>
              ${{badge}}
            </div>
          </div>
        </a>
      `;
    }}

    function render(shuffle=true) {{
      const pool = getFiltered();
      document.getElementById("poolCount").textContent = `후보 ${{pool.length}}개`;
      if (pool.length === 0) {{
        document.getElementById("pickedGrid").innerHTML = '<div class="col-span-full text-center py-8 text-xs text-slate-400 bg-slate-900/60 rounded-xl border border-slate-800">이 조건에 맞는 상품이 없어요! 다른 예산이나 대상을 눌러 보세요.</div>';
                return;
      }}
      const copy = [...pool];
      if (shuffle) copy.sort(() => Math.random() - 0.5);
      const top3 = copy.slice(0, 3);
      document.getElementById("pickedGrid").innerHTML = top3.map(x => cardHtml(x, true)).join("");
      
    }}

    function resetIdle() {{
      const pool = getFiltered();
      document.getElementById("poolCount").textContent = `후보 ${{pool.length}}개`;
      document.getElementById("pickedGrid").innerHTML = '<div class="col-span-full text-center py-8 text-xs text-slate-400 bg-slate-900/50 rounded-xl border border-slate-800">위에서 예산이랑 대상을 고른 뒤 <span class="text-amber-300 font-bold">🎰 선물 3개 뽑기!</span>를 눌러 보세요</div>';
    }}
    document.querySelectorAll(".b-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        if (spinning) return;
        document.querySelectorAll(".b-btn").forEach(b => b.classList.remove("chip-active"));
        btn.classList.add("chip-active");
        curBudget = btn.dataset.b;
    
    document.getElementById("shareBtn").addEventListener("click", async () => {{
      const shareData = {{
        title: "🎁 연말·크리스마스 선물 자판기 | Buying sense",
        text: "예산이랑 받을 사람 고르면 3초 만에 선물 3개 뽑아줌! 너도 뽑아 봐 ㅋㅋ",
        url: "https://sweet-cucumber.github.io/shoping-connect/gift-picker.html"
      }};
      if (navigator.share) {{
        try {{ await navigator.share(shareData); return; }} catch (e) {{}}
      }}
      try {{
        await navigator.clipboard.writeText(shareData.url);
        const btn = document.getElementById("shareBtn");
        const orig = btn.textContent;
        btn.textContent = "✅ 링크 복사 완료!";
        setTimeout(() => {{ btn.textContent = orig; }}, 2000);
      }} catch (e) {{}}
    }});
    resetIdle();
      }});
    }});
    document.querySelectorAll(".t-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        if (spinning) return;
        document.querySelectorAll(".t-btn").forEach(b => b.classList.remove("chip-active"));
        btn.classList.add("chip-active");
        curTag = btn.dataset.t;
        resetIdle();
      }});
    }});
    let spinning = false;
    document.getElementById("spinBtn").addEventListener("click", () => {{
      if (spinning) return;
      const pool = getFiltered();
      if (pool.length === 0) {{ render(true); return; }}
      spinning = true;
      const btn = document.getElementById("spinBtn");
      const box = document.getElementById("gachaBox");
      const msg = document.getElementById("gachaMsg");
      const grid = document.getElementById("pickedGrid");
      btn.disabled = true;
      btn.classList.add("opacity-60");
      grid.classList.add("hidden");
      box.classList.remove("hidden");
      box.scrollIntoView({{ behavior: "smooth", block: "center" }});
      msg.textContent = "예산이랑 상대에 맞는 캡슐 고르는 중...";
      setTimeout(() => {{ msg.textContent = "달그락달그락... 곧 나옵니다! 🎁"; }}, 1000);
      setTimeout(() => {{ msg.textContent = "✨ 펑! 선물 3개 나왔어요!"; }}, 2200);
      setTimeout(() => {{
        box.classList.add("hidden");
        grid.classList.remove("hidden");
        render(true);
        grid.querySelectorAll("a").forEach((el, i) => {{
          el.classList.add("pop-card");
          el.style.animationDelay = `${{i * 0.14}}s`;
        }});
        btn.disabled = false;
        btn.classList.remove("opacity-60");
        spinning = false;
      }}, 2900);
    }});

    const NS = "sweet-cucumber-shoping-v1";
    const kstNow = new Date(Date.now() + 9 * 3600 * 1000);
    const todayStr = kstNow.toISOString().slice(0, 10);
    const _qp = new URLSearchParams(location.search);
    if (_qp.get("me") === "1") {{ localStorage.setItem("sc_ignore_me", "1"); }}
    else if (_qp.get("me") === "0") {{ localStorage.removeItem("sc_ignore_me"); }}
    const _isMe = localStorage.getItem("sc_ignore_me") === "1";
    function hit(k) {{ if (_isMe) return; fetch(`https://abacus.jasoncameron.dev/hit/${{NS}}/${{k}}`, {{ mode: "no-cors", keepalive: true }}).catch(() => {{}}); }}
    let _lastGiftHit = 0;
    function trackGiftClick(el) {{
      const now = Date.now();
      if (now - _lastGiftHit < 700) return;
      _lastGiftHit = now;
      hit("product_clicks");
      hit(`clicks_${{todayStr}}`);
      hit("clicks_page_gift_picker");
      const pi = el && el.getAttribute ? el.getAttribute("data-pi") : null;
      if (pi !== null && pi !== "") {{
        hit(`prod_${{pi}}`);
        const pn = Number(pi);
        if (isFinite(pn)) hit(`grp_${{Math.floor(pn / 32)}}`);
      }}
    }}
    document.addEventListener("click", (e) => {{
      const a = e.target && e.target.closest ? e.target.closest("a") : null;
      if (a && a.href && (a.href.indexOf("naver.me") !== -1 || a.href.indexOf("coupa.ng") !== -1 || a.href.indexOf("link.coupang.com") !== -1)) trackGiftClick(a);
    }}, true);
    if (!_isMe) {{
      hit("total_views");
      hit("views_gift_picker");
      hit(`day_${{todayStr}}`);
      hit(`day_${{todayStr}}_gift_picker`);
      if (!localStorage.getItem("sc_uv_v1")) {{
        localStorage.setItem("sc_uv_v1", "1");
        hit("unique_visitors");
      }}
    }}

    resetIdle();
  </script>
</body>
</html>
"""

with open("work/selectnote/gift-picker.html", "w", encoding="utf-8") as f:
    f.write(html)
print(f"Generated gift-picker.html with {len(gift_items)} giftable items")
