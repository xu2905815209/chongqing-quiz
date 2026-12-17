// Service Worker: 只缓存页面壳 + 用户主动保存的离线包。
// 不缓存登录响应、密码、题库 API、题图接口。
const SHELL_CACHE = "quiz-shell-v2";
const OFFLINE_CACHE = "quiz-offline-v1";
const SHELL = ["/", "/manifest.webmanifest", "/icon.svg"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(SHELL_CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k.startsWith("quiz-shell-") && k !== SHELL_CACHE).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET") return; // 登录 POST 等一律直连，不缓存
  if (url.pathname === "/offline/bundle.json") {
    e.respondWith(caches.open(OFFLINE_CACHE).then((c) => c.match("/offline/bundle.json"))
      .then((r) => r || new Response('{"error":"no offline bundle"}', { status: 404, headers: { "Content-Type": "application/json" } })));
    return;
  }
  if (url.pathname.startsWith("/api/") || url.pathname.startsWith("/images/") || url.pathname === "/login") {
    return; // 鉴权内容直连网络，绝不进缓存
  }
  if (e.request.mode === "navigate" || SHELL.includes(url.pathname)) {
    // 页面壳：联网优先拿新版，断网用缓存冷启动
    e.respondWith(
      fetch(e.request).then((r) => {
        const copy = r.clone();
        caches.open(SHELL_CACHE).then((c) => c.put(url.pathname === "/" ? "/" : url.pathname, copy));
        return r;
      }).catch(() => caches.match(url.pathname === "/" ? "/" : url.pathname).then((r) => r || caches.match("/")))
    );
  }
});
