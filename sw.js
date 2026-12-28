// 오프라인 실행용 최소 캐시(앱 화면만 캐시, 자료는 항상 서버에서 받음) + 앱 푸시 알림 표시
const C='wp-v41',F=['vendor/jspdf.umd.min.js','vendor/html2canvas.min.js','./','index.html','manifest.json','icon.svg','icon-192.png','icon-512.png','badge-cal-96.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(F)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&!x.startsWith('wpn-')).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
  // 빠른 실행: 저장해 둔 화면을 먼저 보여주고, 새 파일은 뒤에서 받아 다음 실행 때 적용
  const net=fetch(e.request).then(r=>{if(r.ok){const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp))}return r});
  e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(h=>{if(h){e.waitUntil(net.catch(()=>{}));return h}return net.catch(()=>caches.match('index.html'))}))});
// Firebase(FCM) 웹 푸시: {notification:{title,body}, data:{title,body,url}}
self.addEventListener('push',e=>{let d={};try{d=e.data?e.data.json():{}}catch(_){d={notification:{title:'주간회의',body:e.data&&e.data.text()}}}
  const n=d.notification||{},x=d.data||{},title=n.title||x.title||'주간회의',url=x.url||(d.fcmOptions&&d.fcmOptions.link)||self.registration.scope;
  e.waitUntil(self.registration.showNotification(title,{body:n.body||x.body||'',icon:'icon-192.png',badge:'badge-cal-96.png',tag:'weekly-plan',renotify:true,data:{url}}))});
self.addEventListener('notificationclick',e=>{e.notification.close();const url=(e.notification.data&&e.notification.data.url)||self.registration.scope;
  e.waitUntil(clients.matchAll({type:'window',includeUncontrolled:true}).then(ws=>{for(const w of ws)if(w.url.startsWith(self.registration.scope)&&'focus' in w)return w.focus();return clients.openWindow(url)}))});
