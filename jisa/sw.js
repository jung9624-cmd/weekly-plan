// 전국 지사판 오프라인 캐시(화면만 캐시, 자료는 지사 서버에서) + 앱 푸시 알림 표시. 캐시 이름 wpn-*(의성군위지사판 wp-* 와 분리)
const C='wpn-v10',F=['../vendor/jspdf.umd.min.js','../vendor/html2canvas.min.js','./','index.html','manifest.json','../icon.svg','../icon-192.png','../icon-512.png','../badge-cal-96.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(F)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&x.startsWith('wpn-')).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
  if(u.pathname.endsWith('.pdf')||u.pathname.endsWith('.txt'))return; // 안내 PDF·서버 코드는 항상 최신
  const net=fetch(e.request).then(r=>{if(r.ok){const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp))}return r});
  e.respondWith(caches.open(C).then(c=>c.match(e.request,{ignoreSearch:true})).then(h=>{if(h){e.waitUntil(net.catch(()=>{}));return h}return net.catch(()=>caches.match('index.html'))}))});
self.addEventListener('push',e=>{let d={};try{d=e.data?e.data.json():{}}catch(_){d={notification:{title:'주간회의',body:e.data&&e.data.text()}}}
  const n=d.notification||{},x=d.data||{},title=n.title||x.title||'주간회의',url=x.url||(d.fcmOptions&&d.fcmOptions.link)||self.registration.scope;
  e.waitUntil(self.registration.showNotification(title,{body:n.body||x.body||'',icon:'../icon-192.png',badge:'../badge-cal-96.png',tag:'weekly-plan-n',renotify:true,data:{url}}))});
self.addEventListener('notificationclick',e=>{e.notification.close();const url=(e.notification.data&&e.notification.data.url)||self.registration.scope;
  e.waitUntil(clients.matchAll({type:'window',includeUncontrolled:true}).then(ws=>{for(const w of ws)if(w.url.startsWith(self.registration.scope)&&'focus' in w)return w.focus();return clients.openWindow(url)}))});
