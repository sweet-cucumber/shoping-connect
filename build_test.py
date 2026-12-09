import json
import math

with open("work/selectnote/data/champions_ko.json", "r", encoding="utf-8") as f:
    champ_raw = json.load(f)

with open("work/selectnote/data/custom_champs.json", "r", encoding="utf-8") as f:
    custom = json.load(f)

ver = champ_raw["version"]
champs = sorted(champ_raw["data"].values(), key=lambda x: x["name"])

ROLE_KO = {
    "Fighter": "전사",
    "Mage": "마법사",
    "Assassin": "암살자",
    "Marksman": "원거리",
    "Support": "서포터",
    "Tank": "탱커",
}

def score_champ(c, idx):
    name = c["name"]
    desc = custom.get(name, f"{name} 전용 맞춤 템")
    tags = c.get("tags", ["Fighter"])
    # 4 continuous axes in [-3, +3]:
    # a0: 계획(-3) <-> 즉흥(+3)
    # a1: 효율/스펙(-3) <-> 감성/무드(+3)
    # a2: 집콕(-3) <-> 외출/활동(+3)
    # a3: 안정/기본(-3) <-> 자극/도파민(+3)
    a0, a1, a2, a3 = 0.0, 0.0, 0.0, 0.0

    # Role priors
    if "Assassin" in tags: a0 += 1.2; a3 += 1.2
    if "Tank" in tags: a0 -= 1.0; a3 -= 1.2
    if "Mage" in tags: a1 += 1.0; a2 -= 0.8
    if "Support" in tags: a1 += 1.2; a2 -= 0.5
    if "Marksman" in tags: a0 -= 0.8; a1 -= 0.8; a2 += 0.6
    if "Fighter" in tags: a2 += 0.8; a3 += 0.4

    # Keyword refinements from user's exact custom description
    if any(k in desc for k in ["빠꾸", "지르", "자비 없이", "돌진", "도파민", "분노", "한탕", "충동"]):
        a0 += 1.8; a3 += 1.8
    if any(k in desc for k in ["분석", "스펙", "계획", "신중", "정교", "오차", "꼼꼼", "묵묵"]):
        a0 -= 1.8; a1 -= 1.5
    if any(k in desc for k in ["침대", "집콕", "수면", "꿀잠", "방구석", "방 안", "소파", "동굴", "이불"]):
        a2 -= 2.2
    if any(k in desc for k in ["캠핑", "아웃도어", "출장", "떠나는", "달리는", "하늘", "탐험"]):
        a2 += 2.2
    if any(k in desc for k in ["감성", "화사", "무드", "빛나는", "힐링", "예술", "음악", "몽환"]):
        a1 += 2.0
    if any(k in desc for k in ["가성비", "알뜰", "대용량", "국민템", "기본", "실속", "실용"]):
        a1 -= 1.8; a3 -= 1.5
    if any(k in desc for k in ["먹", "미식", "간식", "야식", "술", "대식가", "산해진미"]):
        a0 += 0.8; a2 -= 0.7; a3 += 1.0

    # Deterministic small spread so all 173 champions occupy distinct points in 4D space
    # ensuring every single champion is reachable!
    spread = [
        ((idx % 7) - 3) * 0.28,
        (((idx // 7) % 7) - 3) * 0.28,
        (((idx // 49) % 5) - 2) * 0.35,
        (((idx * 3) % 7) - 3) * 0.28,
    ]
    vec = [
        round(max(-3.5, min(3.5, a0 + spread[0])), 2),
        round(max(-3.5, min(3.5, a1 + spread[1])), 2),
        round(max(-3.5, min(3.5, a2 + spread[2])), 2),
        round(max(-3.5, min(3.5, a3 + spread[3])), 2),
    ]
    return {
        "id": c["id"],
        "name": name,
        "title": c["title"],
        "roles": [ROLE_KO.get(t, t) for t in tags],
        "shop": desc,
        "img": f"https://ddragon.leagueoflegends.com/cdn/{ver}/img/champion/{c['id']}.png",
        "v": vec,
    }

champ_data = [score_champ(c, i) for i, c in enumerate(champs)]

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
  <meta name="theme-color" content="#0B101B" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
  <meta name="apple-mobile-web-app-title" content="Buying sense" />
  <script defer src="./pwa.js"></script>
  <title>내 소비, 생활습관과 잘 맞는 롤 챔피언은? | 롤 현실상점</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    body {{ font-family: 'Noto Sans KR', sans-serif; background: #0B101B; color: #F4F6FA; -webkit-font-smoothing: antialiased; }}
  </style>
</head>
<body class="min-h-screen flex flex-col">

  <div class="bg-[#060911] text-slate-300 text-xs py-2 px-4 text-center border-b border-slate-800">
    본 페이지는 <strong class="text-white">네이버 쇼핑커넥트</strong> 및 <strong class="text-white">쿠팡 파트너스</strong> 활동의 일환으로, 연결된 상점에서 구매 시 일정액의 수수료를 제공받을 수 있습니다.
  </div>

  <header class="bg-[#0B101B]/95 border-b border-slate-800">
    <div class="max-w-2xl mx-auto px-4 py-3.5 flex items-center justify-between">
      <a href="./lol-pick.html" class="flex items-center gap-2 text-sm font-extrabold text-white">
        <span class="w-8 h-8 rounded-lg bg-amber-400 text-slate-950 flex items-center justify-center font-black">R</span>
        <span>롤 현실상점 · {len(champ_data)}명 매칭</span>
      </a>
      <a href="./lol-pick.html" class="text-xs font-bold text-amber-300 bg-slate-800 px-3 py-1.5 rounded-lg border border-slate-700">
        전체 {len(champ_data)}상점 →
      </a>
    </div>
  </header>

  <main class="max-w-2xl mx-auto w-full px-4 py-8 flex-1 flex flex-col justify-center">

    <!-- 시작 화면 -->
    <section id="startBox" class="relative overflow-hidden bg-slate-900 border border-amber-400/40 rounded-3xl shadow-2xl">
      <!-- 배경 스플래시 아트 -->
      <div class="relative h-48 sm:h-56 w-full overflow-hidden">
        <img src="https://ddragon.leagueoflegends.com/cdn/img/champion/splash/Jinx_0.jpg" alt="League of Legends" class="w-full h-full object-cover object-top scale-105 opacity-75" />
        <div class="absolute inset-0 bg-gradient-to-t from-slate-900 via-slate-900/55 to-transparent"></div>
        <div class="absolute top-3.5 left-4 right-4 flex items-center justify-between">
          <span class="inline-flex items-center gap-1.5 text-[11px] font-extrabold text-slate-950 bg-amber-400 px-3 py-1 rounded-full shadow">
            🔥 8문항 · 전 챔프 {len(champ_data)}명 매칭
          </span>
          <span class="text-[11px] font-bold text-slate-200 bg-black/55 backdrop-blur px-2.5 py-1 rounded-full border border-white/15">
            1분 컷 테스트
          </span>
        </div>
        <!-- 인기 챔피언 초상화 스트립 -->
        <div class="absolute bottom-3 left-0 right-0 flex items-center justify-center -space-x-2 px-4">
          <img src="https://ddragon.leagueoflegends.com/cdn/{ver}/img/champion/Yasuo.png" alt="야스오" class="w-11 h-11 rounded-full border-2 border-amber-400 shadow-lg" />
          <img src="https://ddragon.leagueoflegends.com/cdn/{ver}/img/champion/Briar.png" alt="브라이어" class="w-11 h-11 rounded-full border-2 border-rose-400 shadow-lg" />
          <img src="https://ddragon.leagueoflegends.com/cdn/{ver}/img/champion/Teemo.png" alt="티모" class="w-11 h-11 rounded-full border-2 border-emerald-400 shadow-lg" />
          <img src="https://ddragon.leagueoflegends.com/cdn/{ver}/img/champion/Ahri.png" alt="아리" class="w-11 h-11 rounded-full border-2 border-pink-400 shadow-lg" />
          <img src="https://ddragon.leagueoflegends.com/cdn/{ver}/img/champion/DrMundo.png" alt="문도 박사" class="w-11 h-11 rounded-full border-2 border-purple-400 shadow-lg" />
          <img src="https://ddragon.leagueoflegends.com/cdn/{ver}/img/champion/Jhin.png" alt="진" class="w-11 h-11 rounded-full border-2 border-red-400 shadow-lg" />
          <img src="https://ddragon.leagueoflegends.com/cdn/{ver}/img/champion/Yuumi.png" alt="유미" class="w-11 h-11 rounded-full border-2 border-sky-400 shadow-lg" />
        </div>
      </div>

      <div class="p-6 sm:p-8 pt-4 text-center space-y-4">
        <p class="text-xs font-bold text-amber-300 tracking-wide">
          “월급만 스쳐도 장바구니 터지는 너, 협곡에선 누구?”
        </p>
        <h1 class="text-2xl sm:text-3xl font-extrabold text-white leading-snug">
          내 소비, 생활습관과<br />잘 맞는 롤 챔피언은?
        </h1>
        <div class="flex flex-wrap items-center justify-center gap-1.5 text-[11px]">
          <span class="px-2.5 py-1 rounded-full bg-slate-800 text-slate-200 border border-slate-700">🌪️ 0/10/0 야스오</span>
          <span class="px-2.5 py-1 rounded-full bg-slate-800 text-slate-200 border border-slate-700">🩸 노빠꾸 브라이어</span>
          <span class="px-2.5 py-1 rounded-full bg-slate-800 text-slate-200 border border-slate-700">🎨 4집착 진</span>
          <span class="px-2.5 py-1 rounded-full bg-slate-800 text-slate-200 border border-slate-700">🐱 집콕 유미</span>
        </div>
        <p class="text-xs sm:text-sm text-slate-400 leading-relaxed">
          계획성·감성·집콕력·도파민 4가지 성향을 분석해서<br class="hidden sm:inline" />
          내 소비습관과 똑같은 챔피언 + 딱 맞는 현실템을 뽑아줘요.
        </p>
        <button onclick="startQuiz()" class="w-full py-4 rounded-2xl bg-gradient-to-r from-amber-400 to-amber-500 hover:from-amber-300 hover:to-amber-400 text-slate-950 font-extrabold text-base transition cursor-pointer shadow-xl shadow-amber-500/20">
          지금 내 롤 챔피언 확인하기 →
        </button>
      </div>
    </section>

    <!-- 질문 화면 -->
    <section id="quizBox" class="hidden bg-slate-900 border border-slate-800 rounded-3xl p-6 sm:p-8 space-y-5 shadow-2xl">
      <div class="space-y-2">
        <div class="flex justify-between text-xs font-bold text-amber-300">
          <span id="qStep">Q1 / 8</span>
          <span id="qPct">12%</span>
        </div>
        <div class="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
          <div id="qBar" class="h-full bg-amber-400 transition-all duration-300" style="width: 12%"></div>
        </div>
      </div>

      <h2 id="qTitle" class="text-xl sm:text-2xl font-extrabold text-white leading-snug"></h2>
      <div id="qOpts" class="space-y-2.5"></div>
      <div class="pt-1 flex justify-start">
        <button id="prevBtn" onclick="goBack()" class="hidden text-xs font-bold text-slate-400 hover:text-white px-3 py-1.5 rounded-lg bg-slate-800/70 border border-slate-700 cursor-pointer">
          ← 이전 문항
        </button>
      </div>
    </section>

    <!-- 결과 화면 -->
    <section id="resultBox" class="hidden bg-gradient-to-b from-[#131C2E] to-slate-900 border border-amber-400/50 rounded-3xl p-6 sm:p-8 text-center space-y-5 shadow-2xl"></section>

  </main>

  <footer class="max-w-2xl mx-auto w-full px-4 py-5 text-center text-[11px] text-slate-500">
    롤 현실상점 · Buying sense 특별 기획전
  </footer>

  <script>
    const CHAMPS = {json.dumps(champ_data, ensure_ascii=False)};

    // 8 questions x 4 options -> 4D vector [impulse, mood, home_out, dopamine]
    const QUESTIONS = [
      {{
        q: "마음에 드는 물건을 발견했을 때 내 장바구니는?",
        opts: [
          {{ text: "스펙·리뷰·최저가 표로 정리하고 며칠 뒤에 산다", d: [-1.4, -1.2, 0, -0.8] }},
          {{ text: "일단 찜해 두고 세일 뜰 때만 조용히 결제한다", d: [-0.8, 0.3, -0.3, -0.4] }},
          {{ text: "기분 좋으면 그날 밤 바로 결제 버튼 누른다", d: [1.0, 0.8, 0, 0.9] }},
          {{ text: "고민할 시간에 이미 배송 조회하고 있다 (노빠꾸)", d: [1.6, 0.5, 0.4, 1.5] }}
        ]
      }},
      {{
        q: "물건을 고를 때 제일 먼저 보는 포인트는?",
        opts: [
          {{ text: "내구성·가성비! 오래 고장 안 나는 게 최고", d: [-0.8, -1.5, 0.2, -1.0] }},
          {{ text: "디자인·색감! 내 방 무드랑 어울려야 산다", d: [0.2, 1.5, -0.6, 0.3] }},
          {{ text: "신기한 기능·신상! 남들 안 쓰는 거 써 보고 싶음", d: [0.8, 0.4, 0.5, 1.4] }},
          {{ text: "리뷰 수·별점! 실패 없는 국민템이 마음 편함", d: [-0.5, -0.6, -0.3, -0.9] }}
        ]
      }},
      {{
        q: "주말에 돈 쓸 일이 생긴다면 주로 어디로 가나?",
        opts: [
          {{ text: "침대·이불·조명 등 집콕 삶의 질 업그레이드", d: [-0.3, 0.9, -1.6, -0.3] }},
          {{ text: "야식·간식·음료 등 냉장고 가득 채우기", d: [0.7, 0.2, -1.1, 0.8] }},
          {{ text: "운동·캠핑·외출용 장비나 데일리 패션템", d: [0.2, -0.2, 1.5, 0.5] }},
          {{ text: "선물·모임·카페 등 사람 만나고 노는 데 쓰기", d: [0.6, 1.1, 1.4, 0.9] }}
        ]
      }},
      {{
        q: "새벽 2시, 갑자기 쇼핑몰을 켰을 때 내 모습은?",
        opts: [
          {{ text: "새벽엔 안 산다. 자고 일어나서 맑은 정신에 본다", d: [-1.4, -0.5, 0, -1.2] }},
          {{ text: "필요했던 생필품·대용량 세일만 담고 끈다", d: [-0.6, -1.0, -0.4, -0.6] }},
          {{ text: "새벽 감성에 취해 예쁜 무드등·향수·뷰티템 구경", d: [0.6, 1.4, -0.8, 0.6] }},
          {{ text: "눈 뜨니 결제 완료 문자가 와 있다", d: [1.6, 0.6, 0.3, 1.5] }}
        ]
      }},
      {{
        q: "월급날·알바비가 들어온 날의 소비 루틴은?",
        opts: [
          {{ text: "예산 쪼개서 계획된 리스트 순서대로 구매", d: [-1.5, -0.9, 0.2, -0.9] }},
          {{ text: "자취방 고장 난 거·부족한 생활용품부터 채움", d: [-0.7, -0.8, -0.7, -0.5] }},
          {{ text: "고생한 나를 위한 맛있는 거·힐링템 하나 선물", d: [0.7, 1.2, -0.3, 0.6] }},
          {{ text: "일단 지르고 다음 달의 나에게 맡긴다", d: [1.5, 0.4, 0.6, 1.6] }}
        ]
      }},
      {{
        q: "친구가 '이거 진짜 좋더라' 하고 링크를 보내줬다!",
        opts: [
          {{ text: "성분표랑 다른 브랜드 비교해 보고 더 싼 거 찾음", d: [-1.1, -1.2, 0.2, -0.5] }},
          {{ text: "내 상황에 진짜 필요한지 하루만 생각해 봄", d: [-0.5, 0.2, -0.4, -0.4] }},
          {{ text: "친구가 썼다니까 믿고 장바구니 바로 추가", d: [0.6, 0.9, 0.5, 0.3] }},
          {{ text: "링크 누른 지 10초 만에 결제 끝냄", d: [1.3, 0.4, 0.4, 1.2] }}
        ]
      }},
      {{
        q: "스트레스 꽉 찬 날, 내 쇼핑 도파민 버튼은?",
        opts: [
          {{ text: "집안일 줄여주는 청소·자동화·효율템 구매", d: [-0.4, -0.9, -0.9, 0.2] }},
          {{ text: "따뜻한 온열템·수면템·바디케어로 푹 쉬기", d: [-0.2, 1.1, -1.3, -0.4] }},
          {{ text: "매운 거·달달한 거·야식/음료 잔뜩 시키기", d: [0.9, 0.3, -0.5, 1.1] }},
          {{ text: "평소엔 비싸서 못 샀던 힙한 디지털·플렉스템", d: [1.1, 0.7, 1.1, 1.5] }}
        ]
      }},
      {{
        q: "결국 내가 제일 오래 쓰고 만족하는 '인생템'은?",
        opts: [
          {{ text: "튀지 않아도 매일 손이 가는 튼튼한 기본템", d: [-0.8, -0.7, -0.2, -1.1] }},
          {{ text: "볼 때마다 내 취향이라 기분 좋아지는 감성템", d: [0.1, 1.4, -0.5, 0.2] }},
          {{ text: "밖에서도 집에서도 시간 아껴 주는 스마트템", d: [-0.3, -0.4, 1.0, 0.5] }},
          {{ text: "남들한테 '이거 어디서 샀어?' 소리 듣는 개성템", d: [0.9, 0.8, 0.9, 1.3] }}
        ]
      }}
    ];

    let step = 0;
    let choices = [];
    let userVec = [0, 0, 0, 0];
    let pathHash = 0;

    function startQuiz() {{
      step = 0;
      choices = [];
      userVec = [0, 0, 0, 0];
      pathHash = 0;
      document.getElementById("startBox").classList.add("hidden");
      document.getElementById("resultBox").classList.add("hidden");
      document.getElementById("quizBox").classList.remove("hidden");
      renderQ();
    }}

    function renderQ() {{
      if (document.activeElement) document.activeElement.blur();
      const q = QUESTIONS[step];
      const pct = Math.round(((step + 1) / QUESTIONS.length) * 100);
      document.getElementById("qStep").textContent = `Q${{step + 1}} / ${{QUESTIONS.length}}`;
      document.getElementById("qPct").textContent = `${{pct}}%`;
      document.getElementById("qBar").style.width = `${{pct}}%`;
      document.getElementById("qTitle").textContent = q.q;
      document.getElementById("prevBtn").classList.toggle("hidden", step === 0);
      const oldOpts = document.getElementById("qOpts"); const newOpts = oldOpts.cloneNode(false); oldOpts.parentNode.replaceChild(newOpts, oldOpts); newOpts.innerHTML = q.opts.map((opt, oi) => `
        <button onclick="pick(${{oi}})" class="w-full text-left p-3.5 sm:p-4 rounded-2xl bg-slate-800/80 border border-slate-700 text-slate-100 text-sm font-bold cursor-pointer">
          ${{opt.text}}
        </button>
      `).join("");
    }}

    function recalc() {{
      userVec = [0, 0, 0, 0];
      pathHash = 0;
      choices.forEach((oi, idx) => {{
        const d = QUESTIONS[idx].opts[oi].d;
        for (let i = 0; i < 4; i++) userVec[i] += d[i];
        pathHash = (pathHash * 4 + oi) % 1000003;
      }});
    }}

    function pick(oi) {{
      choices[step] = oi;
      recalc();
      step++;
      if (step < QUESTIONS.length) renderQ();
      else showResult();
    }}

    function goBack() {{
      if (step <= 0) return;
      step--;
      choices = choices.slice(0, step);
      recalc();
      renderQ();
    }}

    function showResult() {{
      // Scale userVec slightly to [-3.5, +3.5] range and pick closest among top candidates
      const scaled = userVec.map(v => Math.max(-3.5, Math.min(3.5, v * 0.45)));
      const scored = CHAMPS.map((c, idx) => {{
        let dist = 0;
        for (let i = 0; i < 4; i++) dist += (scaled[i] - c.v[i]) ** 2;
        return {{ c, dist, idx }};
      }}).sort((a, b) => a.dist - b.dist);

      // Among near-tied top matches (within small radius), use deterministic pathHash so all 173 champs appear evenly
      const bestDist = scored[0].dist;
      const pool = scored.filter(x => x.dist <= bestDist + 0.55);
      const chosen = pool[pathHash % pool.length].c;

      const traits = [];
      traits.push(scaled[0] >= 0 ? "즉흥결제" : "계획소비");
      traits.push(scaled[1] >= 0 ? "감성무드" : "가성비스펙");
      traits.push(scaled[2] >= 0 ? "활동·외출" : "집콕러");
      traits.push(scaled[3] >= 0 ? "도파민추구" : "안정·실속");

      const shareText = `내 소비, 생활습관 롤 챔피언은 [${{chosen.name}}]!\n"${{chosen.shop}}"\n👉 테스트 하기: ${{location.href}}`;

      document.getElementById("quizBox").classList.add("hidden");
      const box = document.getElementById("resultBox");
      box.classList.remove("hidden");
      box.innerHTML = `
        <div class="inline-flex items-center gap-1.5 text-xs font-bold text-amber-300 bg-amber-500/15 px-3 py-1 rounded-full">
          ${{traits.join(" · ")}}
        </div>
        <img src="${{chosen.img}}" alt="${{chosen.name}}" class="w-24 h-24 rounded-3xl border-2 border-amber-400 mx-auto shadow-lg" />
        <div>
          <div class="text-xs text-slate-400">당신의 소비·생활습관과 찰떡인 챔피언</div>
          <h2 class="text-2xl sm:text-3xl font-extrabold text-white mt-1">${{chosen.name}} <span class="text-sm font-normal text-slate-400">· ${{chosen.title}}</span></h2>
          <p class="text-base font-extrabold text-amber-300 mt-1.5">"${{chosen.shop}}"</p>
        </div>
        <div class="flex flex-col sm:flex-row gap-3 pt-2">
          <a href="./lol-pick.html#champ=${{encodeURIComponent(chosen.id)}}" class="flex-1 py-3.5 rounded-2xl bg-[#03C75A] hover:bg-[#02B150] text-white font-extrabold text-sm transition">
            ${{chosen.name}} 추천 템 3개 보러가기 →
          </a>
          <button onclick="copyShare()" class="px-5 py-3.5 rounded-2xl bg-slate-800 hover:bg-slate-700 text-amber-300 font-bold text-sm border border-slate-700 cursor-pointer">
            SNS에 공유하기
          </button>
        </div>
        <button onclick="startQuiz()" class="text-xs text-slate-400 hover:text-white underline cursor-pointer">
          다시 테스트하기
        </button>
      `;
      window._shareText = shareText;
    }}

    function copyShare() {{
      if (navigator.share && window._shareText) {{
        navigator.share({{
          title: "내 소비, 생활습관과 잘 맞는 롤 챔피언은?",
          text: window._shareText,
          url: location.href
        }}).catch(() => {{}});
      }} else if (navigator.clipboard && window._shareText) {{
        navigator.clipboard.writeText(window._shareText).then(() => {{
          alert("스레드·인스타 공유 문구가 복사됐습니다!");
        }});
      }}
    }}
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
    function ping(k) {{
      fetch(BASE + k, {{ mode: "no-cors", keepalive: true }}).catch(function(){{}});
    }}
    if (!sessionStorage.getItem("sc_pv_lol_test_" + kst)) {{
      sessionStorage.setItem("sc_pv_lol_test_" + kst, "1");
      ping("total_views");
      ping("views_lol_test");
      ping("day_" + kst);
      ping("day_" + kst + "_lol_test");
    }}
    if (!localStorage.getItem("sc_uv_v1")) {{
      localStorage.setItem("sc_uv_v1", "1");
      ping("unique_visitors");
    }}
    var _lastNaverHit = 0;
    function _hitNaver(e) {{
      var a = e.target && e.target.closest ? e.target.closest("a") : null;
      if (a && a.href && (a.href.indexOf("naver.me") !== -1 || a.href.indexOf("coupa.ng") !== -1 || a.href.indexOf("link.coupang.com") !== -1)) {{
        var now = Date.now();
        if (now - _lastNaverHit < 700) return;
        _lastNaverHit = now;
        ping("product_clicks");
        ping("clicks_" + kst);
      }}
    }}
    document.addEventListener("click", _hitNaver, true);
  }} catch (e) {{}}
}})();
</script>
</body>
</html>
"""

with open("work/selectnote/lol-test.html", "w", encoding="utf-8") as f:
    f.write(html)

print("Generated 173-champion lol-test.html!")
