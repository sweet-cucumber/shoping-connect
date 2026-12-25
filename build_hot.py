import json
import re
from pathlib import Path

ROOT = Path("work/selectnote")
PRODUCTS_PATH = ROOT / "data" / "products.json"
OUT_PATH = ROOT / "hot-deals.html"


def to_int(v):
    s = re.sub(r"[^0-9]", "", str(v or ""))
    return int(s) if s else 0


def build():
    raw = json.loads(PRODUCTS_PATH.read_text(encoding="utf-8"))
    deals = []
    for p in raw:
        cur = to_int(p.get("p"))
        orig = to_int(p.get("o"))
        if orig > cur > 0:
            disc = round((1 - cur / orig) * 100)
            if disc >= 50:
                deals.append({
                    "i": p["i"],
                    "n": p["n"],
                    "s": p["s"],
                    "p": cur,
                    "o": orig,
                    "disc": disc,
                    "u": p["u"],
                    "g": p["g"],
                    "pi": p["i"],
                })
    deals.sort(key=lambda x: (-x["disc"], x["p"]))

    deals_json = json.dumps(deals, ensure_ascii=False)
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
  <title>🔥 50% 이상 반값 특가 기획전 | Buying sense</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap" rel="stylesheet" />
  <style>
    body {{ font-family: 'Noto Sans KR', sans-serif; background: #FAF9F6; color: #18181B; }}
    .line-clamp-2 {{ display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
  </style>
</head>
<body class="min-h-screen flex flex-col">
  <div class="bg-zinc-900 text-zinc-300 text-[11px] py-2 px-4 text-center">
    이 페이지는 네이버 브랜드커넥트(쇼핑커넥트) 및 쿠팡 파트너스 활동의 일환으로, 링크를 통한 구매 시 일정액의 수수료를 제공받을 수 있습니다.
  </div>

  <header class="bg-white border-b border-stone-200 sticky top-0 z-30">
    <div class="max-w-6xl mx-auto px-4 sm:px-6 py-3.5 flex items-center justify-between gap-3">
      <a href="./store.html" class="flex items-center gap-2.5 text-zinc-900 hover:opacity-80 transition">
        <img src="./logo.png" alt="Buying sense" class="w-9 h-9 rounded-xl object-cover border border-stone-200" />
        <div>
          <div class="text-sm sm:text-base font-extrabold tracking-tight">Buying sense</div>
          <div class="text-[11px] text-zinc-500">← 전체 스토어로 돌아가기</div>
        </div>
      </a>
      <span class="px-3 py-1 rounded-full bg-red-600 text-white text-xs font-extrabold">
        🔥 50%↑ 특가 <span id="dealCount">{len(deals)}</span>개
      </span>
    </div>
  </header>

  <section class="max-w-6xl mx-auto w-full px-4 sm:px-6 pt-6 pb-4">
    <div class="rounded-2xl bg-gradient-to-r from-red-600 to-rose-600 text-white p-5 sm:p-7 shadow-sm flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
      <div>
        <div class="inline-block px-2.5 py-0.5 rounded-md bg-white/20 text-[11px] font-extrabold mb-2">HOT DEAL EXHIBITION</div>
        <h1 class="text-xl sm:text-2xl font-black tracking-tight">🔥 50% 이상 반값 특가 기획전</h1>
        <p class="text-xs sm:text-sm text-rose-100 mt-1">정가 대비 50% 이상 할인 중인 상품만 할인율 높은 순으로 모았습니다.</p>
      </div>
      <div class="flex items-center gap-2 shrink-0">
        <input id="qInput" type="search" oninput="render()" placeholder="상품·브랜드 검색..." class="w-full sm:w-56 px-3.5 py-2 rounded-xl bg-white text-zinc-900 text-xs font-medium placeholder-zinc-400 focus:outline-none" />
      </div>
    </div>
  </section>

  <main class="max-w-6xl mx-auto w-full px-4 sm:px-6 pb-12 flex-1">
    <div id="grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4"></div>
  </main>

  <script>
    const DEALS = {deals_json};
    function fmt(n) {{ return Number(n || 0).toLocaleString('ko-KR'); }}
    function esc(s) {{
      return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    }}
    function render() {{
      const q = (document.getElementById('qInput').value || '').trim().toLowerCase();
      const list = q ? DEALS.filter(d => (d.n + ' ' + d.s).toLowerCase().includes(q)) : DEALS;
      document.getElementById('dealCount').textContent = list.length;
      const grid = document.getElementById('grid');
      if (!list.length) {{
        grid.innerHTML = '<div class="col-span-full text-center py-16 text-sm text-zinc-500">검색 결과가 없습니다.</div>';
        return;
      }}
      grid.innerHTML = list.map(d => `
        <article class="bg-white rounded-2xl border border-stone-200 overflow-hidden shadow-xs hover:shadow-md transition flex flex-col">
          <div class="relative w-full h-52 bg-stone-100 overflow-hidden border-b border-stone-100">
            <img src="${{esc(d.g)}}" alt="${{esc(d.n)}}" loading="lazy" class="w-full h-full object-cover" />
            <span style="background:#dc2626;color:#ffffff;" class="absolute top-3 left-3 px-2.5 py-1 rounded-md text-xs font-extrabold shadow-xs">
              🔥 ${{d.disc}}% 할인
            </span>
          </div>
          <div class="p-4 flex-1 flex flex-col justify-between gap-3">
            <div>
              <div class="text-[11px] font-semibold text-zinc-500">${{esc(d.s)}}</div>
              <h2 class="text-sm font-bold text-zinc-900 mt-0.5 line-clamp-2 leading-snug">${{esc(d.n)}}</h2>
            </div>
            <div class="flex items-end justify-between gap-2 pt-2 border-t border-stone-100">
              <div>
                <div class="text-[11px] text-zinc-400 line-through">${{fmt(d.o)}}원</div>
                <div class="text-lg font-black text-red-600">${{fmt(d.p)}}원</div>
              </div>
              <a href="${{esc(d.u)}}" data-pi="${{d.i}}" target="_blank" rel="noopener" class="px-4 py-2 rounded-xl ${{(d.u && (d.u.indexOf('link.coupang.com') !== -1 || d.u.indexOf('coupa.ng') !== -1)) ? 'bg-[#E52528] hover:bg-[#C81E22]' : 'bg-[#03C75A] hover:bg-[#02B150]'}} text-white text-xs font-extrabold transition shrink-0">
                구매하러 가기 →
              </a>
            </div>
          </div>
        </article>
      `).join('');
    }}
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
      if (!sessionStorage.getItem("sc_pv_hot_deals_" + kst)) {{
        sessionStorage.setItem("sc_pv_hot_deals_" + kst, "1");
        ping("total_views");
        ping("views_hot_deals");
        ping("day_" + kst);
        ping("day_" + kst + "_hot_deals");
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
        ping("clicks_page_hot_deals");
        var pi2 = a.getAttribute("data-pi");
        if (pi2 !== null && pi2 !== "") {{
          ping("prod_" + pi2);
          var pn2 = Number(pi2);
          if (isFinite(pn2)) ping("grp_" + Math.floor(pn2 / 32));
        }}
      }}
    }}
    document.addEventListener("click", _hitNaver, true);
    }} catch (e) {{}}
  }})();
  </script>
</body>
</html>
"""
    OUT_PATH.write_text(html, encoding="utf-8")
    print(f"Generated hot-deals.html with {len(deals)} items!")


if __name__ == "__main__":
    build()
