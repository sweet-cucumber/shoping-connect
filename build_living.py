import json, re

products = json.load(open("work/selectnote/data/products.json", encoding="utf-8"))

def parse_price(pstr):
    digits = re.sub(r"[^0-9]", "", str(pstr or ""))
    return int(digits) if digits else 0

buckets = {"warm": [], "clean": [], "food": [], "mood": [], "sleep": []}
for p in products:
    pn = parse_price(p.get("p"))
    if pn <= 0:
        continue
    orig = parse_price(p.get("o"))
    d_val = round((1 - pn / orig) * 100) if orig > pn > 0 else 0
    item = {
        "n": p["n"],
        "s": p.get("s", ""),
        "p": f"{pn:,}원",
        "d": d_val,
        "u": p["u"],
        "i": p.get("g", ""),
        "pi": p["i"],
    }
    n = p["n"]
    if any(k in n for k in ["탄소매트","전기매트","온풍기","난방","히터","가습기","이불","담요","수면"]):
        buckets["warm"].append(item)
    if any(k in n for k in ["청소기","음식물","주방세제","보풀제거기","살균","건조","수건","세제","도마"]):
        buckets["clean"].append(item)
    if any(k in n for k in ["에어프라이어","프라이팬","냄비","라면","마라탕","닭꼬치","한우","곰탕","과메기","감귤","두유","계란"]):
        buckets["food"].append(item)
    if any(k in n for k in ["무드등","디퓨저","향수","화분","다육","거울","트리","스피커"]):
        buckets["mood"].append(item)
    if any(k in n for k in ["베개","매트리스","차렵이불","탄소매트","안마기","마사지건"]):
        buckets["sleep"].append(item)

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
  <meta name="theme-color" content="#0b0f17" />
  <title>자취력 생존 등급 테스트 | Buying sense</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    html {{ background: #0b0f17; min-height: 100%; overscroll-behavior-y: none; }}
    body {{ background: radial-gradient(circle at top, #1e293b 0%, #0b0f17 60%); color: #f8fafc; min-height: 100dvh; font-family: -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Pretendard", sans-serif; }}
  </style>
</head>
<body class="pb-16">
  <div class="bg-slate-950/90 border-b border-slate-800 px-4 py-2 text-[11px] text-slate-400 text-center">
    본 페이지는 네이버 쇼핑커넥트 및 쿠팡 파트너스 활동의 일환으로 판매 발생 시 일정액의 수수료를 제공받습니다.
  </div>

  <header class="max-w-2xl mx-auto px-4 pt-5 pb-3 flex items-center justify-between">
    <a href="index.html" class="text-xs text-emerald-300 hover:underline font-semibold">← Buying sense 홈</a>
    <a href="gift-picker.html" class="text-xs text-rose-300 hover:underline font-semibold">🎁 선물 자판기 →</a>
  </header>

  <main class="max-w-2xl mx-auto px-4">
    <section id="introBox" class="rounded-2xl bg-slate-900/90 border border-slate-700/80 p-6 text-center shadow-2xl">
      <div class="inline-block px-3 py-1 rounded-full bg-amber-500/20 border border-amber-400/40 text-amber-300 text-xs font-bold mb-3">
        🏠 원룸 생존력 판독기
      </div>
      <h1 class="text-2xl sm:text-3xl font-extrabold text-white mb-2">
        내 자취력 생존 등급은 몇 티어?
      </h1>
      <p class="text-xs sm:text-sm text-slate-300 mb-6">
        질문 6개만 고르면 자취 티어 판정 + 지금 내 방에 제일 시급한 꿀템 3개 딱 뽑아 드림!
      </p>
      <button id="startBtn" class="w-full sm:w-auto px-8 py-3.5 rounded-2xl bg-gradient-to-r from-emerald-500 to-teal-500 text-white font-extrabold text-base shadow-lg active:scale-95 transition">
        🚀 자취력 측정 시작하기
      </button>
    </section>

    <section id="quizBox" class="hidden rounded-2xl bg-slate-900/90 border border-slate-700/80 p-5 sm:p-6 shadow-2xl">
      <div class="flex items-center justify-between text-xs text-slate-400 mb-3">
        <span id="qStep" class="font-bold text-emerald-300">1 / 6</span>
        <button id="prevBtn" class="hidden text-slate-400 hover:text-white">← 이전 문항</button>
      </div>
      <div class="w-full h-2 bg-slate-800 rounded-full overflow-hidden mb-5">
        <div id="qBar" class="h-full bg-emerald-500 transition-all duration-300" style="width:16%"></div>
      </div>
      <h2 id="qTitle" class="text-lg sm:text-xl font-extrabold text-white mb-4 leading-snug"></h2>
      <div id="qOpts" class="space-y-2.5"></div>
    </section>

    <section id="loadingBox" class="hidden rounded-2xl bg-slate-900/90 border border-emerald-500/40 p-10 text-center shadow-2xl">
      <div class="text-5xl animate-bounce mb-4">🏠</div>
      <div id="loadingMsg" class="text-lg font-extrabold text-emerald-300 animate-pulse">자취방 생존력 채점 중...</div>
      <div class="text-xs text-slate-400 mt-2">잠시만 기다려 주세요</div>
    </section>

    <section id="resultBox" class="hidden space-y-5">
      <div class="rounded-2xl bg-gradient-to-br from-slate-900 to-slate-950 border-2 border-emerald-500/50 p-6 text-center shadow-2xl">
        <div id="resBadge" class="inline-block px-3 py-1 rounded-full bg-emerald-500/20 text-emerald-300 text-xs font-extrabold mb-2"></div>
        <h2 id="resTitle" class="text-2xl sm:text-3xl font-extrabold text-white mb-2"></h2>
        <p id="resDesc" class="text-xs sm:text-sm text-slate-300 leading-relaxed mb-5"></p>
        <div class="flex flex-col sm:flex-row gap-2.5 justify-center">
          <button id="shareBtn" class="px-6 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-extrabold text-sm active:scale-95 transition">
            🔗 내 자취 등급 공유하기
          </button>
          <button id="retryBtn" class="px-5 py-3 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-600 text-slate-200 font-bold text-sm">
            🔄 다시 테스트
          </button>
        </div>
      </div>

      <div>
        <h3 id="recHead" class="text-sm font-bold text-amber-300 mb-2.5"></h3>
        <div id="recGrid" class="grid grid-cols-1 sm:grid-cols-3 gap-3"></div>
      </div>
    </section>
  </main>

  <script>
    const BUCKETS = {json.dumps(buckets, ensure_ascii=False)};
    const QUESTIONS = [
      {{
        q: "1. 겨울 자취방, 집에 들어왔을 때 내 루틴은?",
        opts: [
          {{ t: "보일러비 무서워서 수면잠옷 3겹 껴입고 버팀", s: 1, need: "warm" }},
          {{ t: "창문 틈새 바람 들어오는데 그냥 이불 덮고 잠", s: 0, need: "warm" }},
          {{ t: "가습기+온도 맞춰두고 따뜻한 차 한 잔 마심", s: 3, need: "mood" }},
          {{ t: "일단 보일러 돌리고 탄소매트/이불 속으로 직행", s: 2, need: "warm" }}
        ]
      }},
      {{
        q: "2. 밥 먹고 난 뒤 설거지와 음식물 쓰레기는?",
        opts: [
          {{ t: "모아서 하루 한 번은 꼭 치움", s: 2, need: "clean" }},
          {{ t: "먹자마자 바로 설거지하고 싱크대 물기까지 닦음", s: 3, need: "clean" }},
          {{ t: "배달 용기 위주라 설거지할 그릇 자체가 없음", s: 0, need: "food" }},
          {{ t: "내일 할 일… 싱크대에 그릇 탑 쌓여 있음", s: 1, need: "clean" }}
        ]
      }},
      {{
        q: "3. 내 자취방 의자 위 상태는?",
        opts: [
          {{ t: "침대가 곧 옷장이고 식탁이자 소파임", s: 0, need: "sleep" }},
          {{ t: "옷 산(山)이 세워져 있어서 앉을 자리가 없음", s: 1, need: "clean" }},
          {{ t: "자주 입는 외투 1~2벌 정도만 걸려 있음", s: 2, need: "clean" }},
          {{ t: "아무것도 없음. 옷은 전부 옷걸이에 걸려 있음", s: 3, need: "mood" }}
        ]
      }},
      {{
        q: "4. 저녁 9시, 출출해졌을 때 내 선택은?",
        opts: [
          {{ t: "에어프라이어나 밀키트로 10분 컷 완성", s: 2, need: "food" }},
          {{ t: "물 한 잔 마시고 자거나 과자로 때움", s: 0, need: "food" }},
          {{ t: "냉장고 재료로 간단히 요리해 먹음", s: 3, need: "food" }},
          {{ t: "배달앱 켜고 최소주문금액 맞추느라 고민함", s: 1, need: "food" }}
        ]
      }},
      {{
        q: "5. 집에서 손님이 놀러 온다고 했을 때 반응은?",
        opts: [
          {{ t: "절대 못 부름. 카페에서 만나자고 함", s: 0, need: "clean" }},
          {{ t: "언제든 환영! 디퓨저 향도 은은하게 깔려 있음", s: 3, need: "mood" }},
          {{ t: "보이는 짐 다 이불 속이나 장롱에 쑤셔 넣음", s: 1, need: "mood" }},
          {{ t: "30분만 주면 쓸고 닦고 깔끔하게 세팅 가능", s: 2, need: "clean" }}
        ]
      }},
      {{
        q: "6. 잠들기 전 내 침대 위 컨디션은?",
        opts: [
          {{ t: "폰 보다가 스르르 잠드는데 목·어깨가 좀 뻐근함", s: 2, need: "sleep" }},
          {{ t: "불 켜진 채로 기절하듯 잠들고 아침에 후회함", s: 0, need: "sleep" }},
          {{ t: "무드등 켜고 뽀송한 침구에서 푹 자는 편", s: 3, need: "sleep" }},
          {{ t: "건조해서 자다가 목 칼칼해서 한 번씩 깸", s: 1, need: "warm" }}
        ]
      }}
    ];

    const TIERS = [
      {{ min: 15, badge: "👑 S티어", title: "살림 9단 자취 마스터", desc: "이 정도면 원룸이 아니라 1인용 부티크 호텔 수준! 동네 자취생들한테 살림 강의해도 될 레벨이야." }},
      {{ min: 12, badge: "🔥 A티어", title: "눈치백단 생존왕", desc: "할 건 딱 하고 챙길 건 다 챙기는 효율 만렙 자취생! 가성비 꿀템만 더해 주면 완벽해." }},
      {{ min: 9, badge: "🛋️ B티어", title: "감성 원룸러", desc: "겉보기엔 멀쩡하고 감성도 챙겼는데, 자세히 보면 의자 위 빨래랑 미룬 집안일이 숨어 있는 현실 자취생!" }},
      {{ min: 6, badge: "❄️ C티어", title: "추위·건조 취약형", desc: "아끼느라 보일러·가습기 참다가 겨울마다 고생하는 타입! 작은 자취템 하나만 들여도 삶의 질이 확 올라가." }},
      {{ min: 3, badge: "🍜 D티어", title: "배달·야식 의존형", desc: "냉장고엔 생수랑 소스통만 남아 있고, 배달앱 VIP 등급 찍은 전형적인 1인 가구!" }},
      {{ min: 0, badge: "🆘 F티어", title: "엄마찬스 시급형", desc: "자취방에서 '생활'이 아니라 '생존'만 겨우 하는 중 ㅋㅋ 지금 당장 기본 생존템부터 세팅하자!" }}
    ];

    let idx = 0;
    let answers = [];
    let lastTierTitle = "";

    function showStep() {{
      const q = QUESTIONS[idx];
      document.getElementById("qStep").textContent = `${{idx + 1}} / ${{QUESTIONS.length}}`;
      document.getElementById("qBar").style.width = `${{((idx + 1) / QUESTIONS.length) * 100}}%`;
      document.getElementById("prevBtn").classList.toggle("hidden", idx === 0);
      document.getElementById("qTitle").textContent = q.q;

      const box = document.getElementById("qOpts");
      box.innerHTML = "";
      q.opts.forEach((opt) => {{
        const btn = document.createElement("button");
        btn.className = "w-full text-left px-4 py-3.5 rounded-xl bg-slate-800/80 border border-slate-700 text-sm text-slate-100 active:bg-emerald-600 transition";
        btn.textContent = opt.t;
        btn.addEventListener("click", () => {{
          answers[idx] = opt;
          if (idx + 1 < QUESTIONS.length) {{
            idx++;
            showStep();
          }} else {{
            showResult();
          }}
        }});
        box.appendChild(btn);
      }});
    }}

    function showResult() {{
      document.getElementById("quizBox").classList.add("hidden");
      const lb = document.getElementById("loadingBox");
      const lm = document.getElementById("loadingMsg");
      lb.classList.remove("hidden");
      lm.textContent = "자취방 생존력 채점 중...";
      setTimeout(() => {{ lm.textContent = "1인 가구 티어 계산하는 중..."; }}, 950);
      setTimeout(() => {{ lm.textContent = "과연… 몇 티어가 나올까요? 👀"; }}, 1900);
      setTimeout(() => {{
        lb.classList.add("hidden");
        document.getElementById("resultBox").classList.remove("hidden");
        renderResultContent();
      }}, 2800);
    }}

    function renderResultContent() {{

      const total = answers.reduce((a, b) => a + b.s, 0);
      const tier = TIERS.find(t => total >= t.min) || TIERS[TIERS.length - 1];
      lastTierTitle = `${{tier.badge}} ${{tier.title}}`;

      document.getElementById("resBadge").textContent = `${{tier.badge}} · ${{total}} / 18점`;
      document.getElementById("resTitle").textContent = tier.title;
      document.getElementById("resDesc").textContent = tier.desc;

      // Pick most-needed category from lowest-scoring answers
      const sorted = [...answers].sort((a, b) => a.s - b.s);
      const needKey = sorted[0]?.need || "warm";
      const labels = {{
        warm: "🔥 보온·가습 시급! 추천 자취템 TOP 3",
        clean: "🧹 청소·정리 시급! 추천 자취템 TOP 3",
        food: "🍳 간편식·주방 시급! 추천 자취템 TOP 3",
        mood: "💡 방 분위기 업! 추천 감성템 TOP 3",
        sleep: "🛏️ 꿀잠·피로회복! 추천 수면템 TOP 3"
      }};
      document.getElementById("recHead").textContent = labels[needKey];

      const pool = [...(BUCKETS[needKey] || BUCKETS.warm)].sort(() => Math.random() - 0.5).slice(0, 3);
      document.getElementById("recGrid").innerHTML = pool.map(x => {{
        const badge = x.d >= 50
          ? `<span style="background:#dc2626;color:#fff;" class="px-1.5 py-0.5 rounded text-[10px] font-bold">🔥 ${{x.d}}%</span>`
          : (x.d > 0 ? `<span class="px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 text-[10px] font-bold">${{x.d}}%</span>` : "");
        return `
          <a href="${{x.u}}" data-pi="${{x.pi}}" target="_blank" rel="noopener" onclick="trackClick(this)"
             class="flex flex-col rounded-xl bg-slate-900/90 border border-slate-800 hover:border-emerald-400/50 overflow-hidden transition">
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
      }}).join("");
    }}

    document.getElementById("startBtn").addEventListener("click", () => {{
      document.getElementById("introBox").classList.add("hidden");
      document.getElementById("quizBox").classList.remove("hidden");
      idx = 0; answers = [];
      showStep();
    }});
    document.getElementById("prevBtn").addEventListener("click", () => {{
      if (idx > 0) {{ idx--; showStep(); }}
    }});
    document.getElementById("retryBtn").addEventListener("click", () => {{
      document.getElementById("resultBox").classList.add("hidden");
      document.getElementById("quizBox").classList.remove("hidden");
      idx = 0; answers = [];
      showStep();
    }});
    document.getElementById("shareBtn").addEventListener("click", async () => {{
      const shareData = {{
        title: "🏠 내 자취력 생존 등급 테스트",
        text: `내 자취 등급은 [${{lastTierTitle}}] 나옴 ㅋㅋ 너는 몇 티어인지 해 봐!`,
        url: "https://sweet-cucumber.github.io/shoping-connect/living-test.html"
      }};
      if (navigator.share) {{
        try {{ await navigator.share(shareData); return; }} catch (e) {{}}
      }}
      try {{
        await navigator.clipboard.writeText(shareData.url);
        const btn = document.getElementById("shareBtn");
        btn.textContent = "✅ 링크 복사 완료!";
        setTimeout(() => {{ btn.textContent = "🔗 내 자취 등급 공유하기"; }}, 2000);
      }} catch (e) {{}}
    }});

    const NS = "sweet-cucumber-shoping-v1";
    const todayStr = new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10);
    const _qp = new URLSearchParams(location.search);
    if (_qp.get("me") === "1") {{ localStorage.setItem("sc_ignore_me", "1"); }}
    else if (_qp.get("me") === "0") {{ localStorage.removeItem("sc_ignore_me"); }}
    const _isMe = localStorage.getItem("sc_ignore_me") === "1";
    function hit(k) {{ if (_isMe) return; fetch(`https://abacus.jasoncameron.dev/hit/${{NS}}/${{k}}`, {{ mode: "no-cors", keepalive: true }}).catch(() => {{}}); }}
    let _lastLivHit = 0;
    function trackClick(el) {{
      const now = Date.now();
      if (now - _lastLivHit < 700) return;
      _lastLivHit = now;
      hit("product_clicks");
      hit(`clicks_${{todayStr}}`);
      hit("clicks_page_living_test");
      const pi = el && el.getAttribute ? el.getAttribute("data-pi") : null;
      if (pi !== null && pi !== "") {{
        hit(`prod_${{pi}}`);
        const pn = Number(pi);
        if (isFinite(pn)) hit(`grp_${{Math.floor(pn / 32)}}`);
      }}
    }}
    document.addEventListener("click", (e) => {{
      const a = e.target && e.target.closest ? e.target.closest("a") : null;
      if (a && a.href && (a.href.indexOf("naver.me") !== -1 || a.href.indexOf("coupa.ng") !== -1 || a.href.indexOf("link.coupang.com") !== -1)) trackClick(a);
    }}, true);
    if (!_isMe) {{
      hit("total_views");
      hit("views_living_test");
      hit(`day_${{todayStr}}`);
      hit(`day_${{todayStr}}_living_test`);
      if (!localStorage.getItem("sc_uv_v1")) {{
        localStorage.setItem("sc_uv_v1", "1");
        hit("unique_visitors");
      }}
    }}
  </script>
</body>
</html>
"""

with open("work/selectnote/living-test.html", "w", encoding="utf-8") as f:
    f.write(html)
print("Generated living-test.html", {k: len(v) for k, v in buckets.items()})
