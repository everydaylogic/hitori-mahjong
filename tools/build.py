# ui.html + engine.js + tiles.png を1つにまとめ、公開用の index.html・sw.js・manifest.json を書き出す
import re,os,hashlib,json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=open('ui.html').read(); e=open('engine.js').read()
import base64
faces=''.join('.f%s{background-position:%.4f%% %.4f%%}'%(i if i<34 else 'r%d'%(i-34),(i%10)*100/9,(i//10)*100/3) for i in range(37))
s=s.replace('/*TILES*/','data:image/png;base64,'+base64.b64encode(open('tiles.png','rb').read()).decode()).replace('/*FACES*/',faces)
full=s.replace('/*ENGINE*/',e)
os.makedirs('art',exist_ok=True) # art/: Claudeの試遊ページ用(オフライン機能なし)
open('../index.html','w').write(re.sub(r'<meta name="claude:search".*\n','',full))
art=re.sub(r'<!--PWA-->.*?<!--/PWA-->\n','',full,flags=re.S);art=re.sub(r'/\*PWA\*/.*?/\*/PWA\*/\n','',art,flags=re.S)
open('art/index.html','w').write(art)
SW='''var V = 'hitori-mahjong-%s';
var FILES = ['./', './manifest.json', './icon-180.png', './icon-512.png'];
self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(V).then(function (c) {
    return c.addAll(FILES.map(function (f) { return new Request(f, { cache: 'reload' }); }));
  }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (k) {
    return Promise.all(k.map(function (n) { return n !== V && (n.indexOf('hitori-mahjong-') === 0 || /^mahjong-[0-9a-f]{8}$/.test(n)) ? caches.delete(n) : null; /* 自分の古い保存分だけ消す */ }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET') return;
  e.respondWith(caches.open(V).then(function (c) {
    return c.match(e.request.mode === 'navigate' ? './' : e.request, { ignoreSearch: true });
  }).then(function (r) { return r || fetch(e.request); }));
});
'''
v=hashlib.md5((full+SW).encode()).hexdigest()[:8]
open('../sw.js','w').write(SW%v)
json.dump({"name":"ひとり麻雀","short_name":"ひとり麻雀","lang":"ja","start_url":"./","scope":"./","display":"standalone","background_color":"#123d30","theme_color":"#123d30","icons":[{"src":"icon-180.png","sizes":"180x180","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"}]},open('../manifest.json','w'),ensure_ascii=False,indent=1)
