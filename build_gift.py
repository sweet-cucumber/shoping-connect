import json, re

products = json.load(open("work/selectnote/data/products.json", encoding="utf-8"))

def parse_price(pstr):
    digits = re.sub(r"[^0-9]", "", str(pstr or ""))
    return int(digits) if digits else 0

def classify_gift_tags(name, cat):
    tags = []
    if any(k in name for k in ["치이카와","우사기","인형","액막이","변색","코털","마사지","트릭","모몽가"]):
        tags.append("funny")
    if any(k in name for k in ["향수","퍼퓸","디퓨저","핸드크림","립밤","크림","세럼","로션","쿠션","마스크팩","선크림"]):
        tags.append("beauty")
    if any(k in name for k in ["초콜릿","쿠키","감귤","귤","과메기","한우","커피","텀블러","술잔","위스키","언더락","과자","두유"]):
        tags.append("food")
    if any(k in name for k in ["무드등","가습기","이불","탄소매트","담요","슬리퍼","화분","다육","트리","거울","수건"]):
        tags.append("living")
    if any(k in name for k in ["키보드","마우스","거치대","그립톡","스피커","보조배터리","충전","모니터","에어팟"]):
        tags.append("tech")
    if not tags:
        if "뷰티" in cat or "미용" in cat: tags.append("beauty")
        elif "식품" in cat: tags.append("food")
        elif "디지털" in cat: tags.append("tech")
        else: tags.append("living")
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
        "t": classify_gift_tags(n, ""),
    })

html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>연말·크리스마스 마니또 선물 자판기 | Buying sense</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ background: radial-gradient(circle at top, #1a2e25 0%, #0b1116 55%, #070a0f 100%); color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Pretendard", sans-serif; }}
    .chip-active {{ background: #ef4444 !important; color: #fff !important; border-color: #ef4444 !important; font-weight: 700; }}
  </style>
</head>
<body class="min-h-screen pb-16">
  <div class="bg-slate-950/90 border-b border-slate-800 px-4 py-2 text-[11px] text-slate-400 text-center">
    본 페이지는 네이버 쇼핑커넥트 활동의 일환으로 판매 발생 시 일정액의 수수료를 제공받습니다.
  </div>

  <header class="max-w-3xl mx-auto px-4 pt-5 pb-3 flex items-center justify-between">
    <a href="index.html" class="text-xs text-emerald-300 hover:underline font-semibold">← Buying sense 홈</a>
    <a href="lol-test.html" class="text-xs text-amber-300 hover:underline font-semibold">⚔️ 롤 소비 MBTI →</a>
  </header>

  <main class="max-w-3xl mx-auto px-4">
    <section class="rounded-2xl bg-gradient-to-br from-emerald-950/80 via-slate-900 to-rose-950/70 border border-emerald-500/30 p-5 sm:p-6 shadow-xl mb-5 text-center">
      <div class="inline-block px-3 py-1 rounded-full bg-rose-500/20 border border-rose-400/40 text-rose-200 text-xs font-bold mb-2">
        🎄 2026 연말 · 크리스마스 · 마니또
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
            <button data-t="living" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">🏠 자취생·감성</button>
            <button data-t="beauty" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">💄 뷰티·향기</button>
            <button data-t="food" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">🍷 간식·술잔</button>
            <button data-t="funny" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">🤡 킹받는·유니크</button>
            <button data-t="tech" class="t-btn px-3 py-1.5 rounded-full border border-slate-700 bg-slate-900/80 text-xs">💻 데스크·테크</button>
          </div>
        </div>
      </div>

      <button id="spinBtn" class="w-full sm:w-auto px-8 py-3.5 rounded-2xl bg-gradient-to-r from-rose-500 to-amber-500 text-white font-extrabold text-base shadow-lg active:scale-95 transition">
        🎰 선물 3개 뽑기!
      </button>
    </section>

    <section class="mb-7">
      <div class="flex items-center justify-between mb-2.5">
        <h2 class="text-sm font-bold text-amber-300">✨ 오늘의 자판기 픽 TOP 3</h2>
        <span id="poolCount" class="text-xs text-slate-400"></span>
      </div>
      <div id="pickedGrid" class="grid grid-cols-1 sm:grid-cols-3 gap-3"></div>
    </section>

    <section>
      <h2 class="text-sm font-bold text-slate-300 mb-2.5">📋 조건에 맞는 전체 후보</h2>
      <div id="allGrid" class="grid grid-cols-2 sm:grid-cols-3 gap-3"></div>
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
        <a href="${{x.u}}" target="_blank" rel="noopener" onclick="trackGiftClick()"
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
        document.getElementById("allGrid").innerHTML = "";
        return;
      }}
      const copy = [...pool];
      if (shuffle) copy.sort(() => Math.random() - 0.5);
      const top3 = copy.slice(0, 3);
      document.getElementById("pickedGrid").innerHTML = top3.map(x => cardHtml(x, true)).join("");
      document.getElementById("allGrid").innerHTML = pool.slice(0, 30).map(x => cardHtml(x, false)).join("");
    }}

    document.querySelectorAll(".b-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".b-btn").forEach(b => b.classList.remove("chip-active"));
        btn.classList.add("chip-active");
        curBudget = btn.dataset.b;
        render(true);
      }});
    }});
    document.querySelectorAll(".t-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".t-btn").forEach(b => b.classList.remove("chip-active"));
        btn.classList.add("chip-active");
        curTag = btn.dataset.t;
        render(true);
      }});
    }});
    document.getElementById("spinBtn").addEventListener("click", () => render(true));

    function trackGiftClick() {{
      fetch("https://abacus.jasoncameron.dev/hit/sweet-cucumber-shoping-connect/gift_click").catch(() => {{}});
    }}
    fetch("https://abacus.jasoncameron.dev/hit/sweet-cucumber-shoping-connect/gift_pv").catch(() => {{}});

    render(true);
  </script>
</body>
</html>
"""

with open("work/selectnote/gift-picker.html", "w", encoding="utf-8") as f:
    f.write(html)
print(f"Generated gift-picker.html with {len(gift_items)} giftable items")
