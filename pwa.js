/* Buying sense — PWA 공통 스크립트
   1) 서비스 워커(sw.js) 등록  2) 홈 화면에 추가 안내(안드로이드 1탭 / 아이폰 공유 안내) */
(function () {
  'use strict';

  var scriptUrl = (document.currentScript && document.currentScript.src) || location.href;
  var swUrl;
  try { swUrl = new URL('sw.js', scriptUrl).href; } catch (e) { swUrl = 'sw.js'; }

  /* ── 1. 서비스 워커 등록 ─────────────────────────────── */
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function () {
      navigator.serviceWorker.register(swUrl).catch(function () { /* 등록 실패해도 사이트는 정상 동작 */ });
    });
  }

  /* ── 2. 설치 안내 UI ─────────────────────────────────── */
  var ua = navigator.userAgent || '';
  var isIOS = /iphone|ipad|ipod/i.test(ua) ||
              (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var inApp = /KAKAOTALK|Instagram|FBAN|FBAV|Line\/|NAVER\(inapp|everytimeApp/i.test(ua);

  function isStandalone() {
    return (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) ||
           window.navigator.standalone === true;
  }

  var card = null;
  var btn = null;
  var deferredPrompt = null;

  function ready(fn) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn);
    else fn();
  }

  function hideCard() {
    if (card) card.classList.add('hidden');
  }

  /* 모달 스타일(한 번만 주입) */
  function injectStyle() {
    if (document.getElementById('pwa-style')) return;
    var css = '' +
      '.pwa-backdrop{position:fixed;inset:0;z-index:100000;background:rgba(24,24,27,.55);backdrop-filter:blur(3px);display:flex;align-items:flex-end;justify-content:center;padding:0;animation:pwaFade .18s ease-out}' +
      '@media(min-width:640px){.pwa-backdrop{align-items:center;padding:24px}}' +
      '.pwa-sheet{width:100%;max-width:440px;background:#FAF9F6;color:#18181B;border-radius:22px 22px 0 0;padding:22px 20px calc(22px + env(safe-area-inset-bottom));box-shadow:0 -10px 40px rgba(0,0,0,.25);animation:pwaUp .22s ease-out;font-family:-apple-system,BlinkMacSystemFont,"Noto Sans KR",sans-serif}' +
      '@media(min-width:640px){.pwa-sheet{border-radius:22px;padding-bottom:22px}}' +
      '.pwa-head{display:flex;align-items:flex-start;justify-content:space-between;gap:12px}' +
      '.pwa-title{font-size:16px;font-weight:800;margin:0;letter-spacing:-.01em}' +
      '.pwa-sub{font-size:12px;color:#52525B;margin:4px 0 0;line-height:1.55}' +
      '.pwa-x{border:0;background:#EFEEEA;color:#52525B;width:30px;height:30px;border-radius:999px;font-size:15px;line-height:1;cursor:pointer;flex:0 0 auto}' +
      '.pwa-steps{list-style:none;margin:16px 0 0;padding:0;display:grid;gap:10px}' +
      '.pwa-steps li{display:flex;gap:10px;align-items:flex-start;background:#fff;border:1px solid #E7E5E4;border-radius:14px;padding:11px 12px;font-size:13px;line-height:1.5}' +
      '.pwa-num{flex:0 0 auto;width:22px;height:22px;border-radius:999px;background:#03C75A;color:#fff;font-size:12px;font-weight:800;display:grid;place-items:center;margin-top:1px}' +
      '.pwa-key{display:inline-block;background:#F4F4F5;border:1px solid #E4E4E7;border-radius:6px;padding:0 5px;font-weight:700;font-size:12px}' +
      '.pwa-note{margin:14px 0 0;font-size:11.5px;color:#71717A;line-height:1.5}' +
      '.pwa-ok{margin-top:16px;width:100%;border:0;border-radius:14px;background:#18181B;color:#fff;font-weight:800;font-size:14px;padding:13px;cursor:pointer;font-family:inherit}' +
      '@keyframes pwaFade{from{opacity:0}to{opacity:1}}@keyframes pwaUp{from{transform:translateY(18px);opacity:.6}to{transform:translateY(0);opacity:1}}' +
      '.pwa-toast{position:fixed;left:50%;bottom:calc(20px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:100001;background:#18181B;color:#fff;font-size:13px;font-weight:700;padding:11px 16px;border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,.25);font-family:-apple-system,"Noto Sans KR",sans-serif;animation:pwaFade .18s ease-out}' +
      '.hidden{display:none!important}';
    var st = document.createElement('style');
    st.id = 'pwa-style';
    st.textContent = css;
    document.head.appendChild(st);
  }

  function toast(msg) {
    var t = document.createElement('div');
    t.className = 'pwa-toast';
    t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(function () { if (t.parentNode) t.parentNode.removeChild(t); }, 3200);
  }

  function stepsHtml() {
    if (isIOS) {
      return '<ol class="pwa-steps">' +
        '<li><span class="pwa-num">1</span><span>Safari 하단의 <span class="pwa-key">공유</span> 버튼(<span class="pwa-key">□↑</span>)을 눌러요.</span></li>' +
        '<li><span class="pwa-num">2</span><span>목록을 내려 <strong>‘홈 화면에 추가’</strong>를 선택해요.</span></li>' +
        '<li><span class="pwa-num">3</span><span>오른쪽 위 <strong>‘추가’</strong>를 누르면 홈 화면에 <strong>BS</strong> 아이콘이 생겨요.</span></li>' +
        '</ol>' +
        '<p class="pwa-note">' + (inApp ? '지금 카카오톡·인스타그램 같은 앱 안에서 열려 있어요. 오른쪽 위 <strong>···</strong> → <strong>Safari로 열기</strong> 후 위 순서대로 해 주세요.' : '아이폰은 Safari에서만 홈 화면 추가가 됩니다. Chrome·네이버 앱에서 열었다면 Safari로 열어 주세요.') + '</p>';
    }
    return '<ol class="pwa-steps">' +
      '<li><span class="pwa-num">1</span><span>브라우저 오른쪽 위 <span class="pwa-key">⋮</span> 메뉴를 열어요.</span></li>' +
      '<li><span class="pwa-num">2</span><span><strong>‘앱 설치’</strong> 또는 <strong>‘홈 화면에 추가’</strong>를 선택해요.</span></li>' +
      '<li><span class="pwa-num">3</span><span><strong>‘설치’</strong>를 누르면 홈 화면에 <strong>BS</strong> 아이콘이 생겨요.</span></li>' +
      '</ol>' +
      '<p class="pwa-note">' + (inApp ? '지금 카카오톡·인스타그램 같은 앱 안에서 열려 있어요. <strong>Safari·Chrome으로 열기</strong> 후 다시 시도해 주세요.' : '크롬(안드로이드)이라면 화면 아래 버튼 한 번으로 바로 설치할 수 있어요.') + '</p>';
  }

  function openModal() {
    injectStyle();
    if (document.getElementById('pwa-modal')) return;
    var wrap = document.createElement('div');
    wrap.className = 'pwa-backdrop';
    wrap.id = 'pwa-modal';
    wrap.innerHTML =
      '<div class="pwa-sheet" role="dialog" aria-modal="true" aria-labelledby="pwa-title">' +
        '<div class="pwa-head">' +
          '<div><h3 class="pwa-title" id="pwa-title">📲 홈 화면에 추가하기</h3>' +
          '<p class="pwa-sub">주소창 없이 전체 화면으로 열려요. 아이콘만 누르면 Buying sense가 바로 켜집니다.</p></div>' +
          '<button class="pwa-x" type="button" aria-label="닫기">✕</button>' +
        '</div>' +
        stepsHtml() +
        '<button class="pwa-ok" type="button">확인했어요</button>' +
      '</div>';
    document.body.appendChild(wrap);

    function close() { if (wrap.parentNode) wrap.parentNode.removeChild(wrap); document.removeEventListener('keydown', onKey); }
    function onKey(e) { if (e.key === 'Escape') close(); }
    wrap.addEventListener('click', function (e) { if (e.target === wrap) close(); });
    var x = wrap.querySelector('.pwa-x');
    var ok = wrap.querySelector('.pwa-ok');
    if (x) x.addEventListener('click', close);
    if (ok) ok.addEventListener('click', close);
    document.addEventListener('keydown', onKey);
  }

  ready(function () {
    card = document.getElementById('pwa-install-card');
    btn = document.getElementById('pwa-install-btn');
    if (!card && !btn) return;
    if (isStandalone()) { hideCard(); return; }

    if (btn) {
      btn.addEventListener('click', function () {
        if (deferredPrompt) {
          var p = deferredPrompt;
          deferredPrompt = null;
          p.prompt();
          if (p.userChoice && p.userChoice.then) {
            p.userChoice.then(function (res) {
              if (res && res.outcome === 'accepted') toast('홈 화면에 추가하는 중이에요!');
            }).catch(function () {});
          }
        } else {
          openModal();
        }
      });
    }
  });

  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferredPrompt = e;
    if (card) card.classList.remove('hidden');
  });

  window.addEventListener('appinstalled', function () {
    deferredPrompt = null;
    hideCard();
    toast('홈 화면에 추가됐어요!');
  });
})();
