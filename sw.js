/* Buying sense 서비스 워커 — Network-first
   항상 네트워크에서 최신 페이지를 먼저 받아오고, 네트워크가 없을 때만 캐시로 폴백한다.
   → 사이트를 새로 배포해도 사용자가 구버전 캐시에 갇히지 않는다. */
const CACHE_PREFIX = 'buying-sense-';
const CACHE_NAME = CACHE_PREFIX + 'v1';

const CORE_ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './icon-192.png',
  './icon-512.png',
  './apple-touch-icon.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_NAME);
    // 오프라인 첫 화면용 최소 자산만 미리 담아 둔다(하나라도 실패해도 설치는 계속).
    await Promise.all(CORE_ASSETS.map((url) =>
      cache.add(new Request(url, { cache: 'reload' })).catch(() => {})
    ));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names
      .filter((n) => n.startsWith(CACHE_PREFIX) && n !== CACHE_NAME)
      .map((n) => caches.delete(n)));
    await self.clients.claim();
  })());
});

function offlinePage() {
  return new Response(
    '<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">' +
    '<meta name="viewport" content="width=device-width, initial-scale=1">' +
    '<title>오프라인 | Buying sense</title></head>' +
    '<body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#FAF9F6;color:#18181B;font-family:-apple-system,\'Noto Sans KR\',sans-serif;text-align:center;padding:24px">' +
    '<div><div style="font-size:40px">📶</div>' +
    '<h1 style="font-size:18px;margin:12px 0 6px">인터넷 연결이 끊겼어요</h1>' +
    '<p style="font-size:13px;color:#52525B;margin:0">연결을 확인한 뒤 다시 열어 주세요.</p></div>' +
    '</body></html>',
    { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' } }
  );
}

async function networkFirst(request) {
  const cache = await caches.open(CACHE_NAME);
  try {
    const fresh = await fetch(request, { cache: 'no-store' });
    if (fresh && fresh.ok && fresh.type === 'basic') {
      cache.put(request, fresh.clone()).catch(() => {});
    }
    return fresh;
  } catch (err) {
    const cached = await cache.match(request, { ignoreSearch: true });
    if (cached) return cached;
    if (request.mode === 'navigate') {
      const home = (await cache.match('./index.html', { ignoreSearch: true })) ||
                   (await cache.match('./', { ignoreSearch: true }));
      if (home) return home;
    }
    return offlinePage();
  }
}

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET') return;

  let url;
  try { url = new URL(request.url); } catch (e) { return; }

  // 외부(CDN·폰트·집계 서버)는 그대로 통과 — 캐시·가로채기 없음
  if (url.origin !== self.location.origin) return;
  // 이 사이트(scope) 안의 요청만 다룬다
  if (!url.pathname.startsWith(new URL(self.registration.scope).pathname)) return;

  event.respondWith(networkFirst(request));
});
