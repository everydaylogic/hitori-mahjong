# 起動直後に設定を開くと、オフライン準備の案内で閉じられないか(準備が遅い場合を再現)
import sys
from playwright.sync_api import sync_playwright
u=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8123/'
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1080,'height':790});pg=c.new_page()
    pg.add_init_script("{const g=Object.getOwnPropertyDescriptor(ServiceWorkerContainer.prototype,'ready').get;Object.defineProperty(ServiceWorkerContainer.prototype,'ready',{get(){return g.call(this).then(r=>new Promise(k=>setTimeout(()=>k(r),1500)))}})}")
    for a,l in (('settings','設定とルール'),('yaku','役の一覧'),('neu','はじめる→対局')):
        pg.goto(u);pg.evaluate("localStorage.removeItem('hitori-mahjong.game')") if a=='neu' else None
        if a=='neu':pg.reload()
        pg.wait_for_timeout(300);pg.click(f'#title [data-a={a}]');pg.wait_for_timeout(200);x=pg.evaluate("!document.getElementById('dlg').classList.contains('hide')||!document.getElementById('game').classList.contains('hide')")
        pg.wait_for_timeout(2200);y=pg.evaluate("!document.getElementById('dlg').classList.contains('hide')||!document.getElementById('game').classList.contains('hide')")
        print(l,'開いた直後',x,'→ 準備完了の後',y,'✓' in pg.inner_text('#off') if pg.locator('#off').is_visible() else '')
    b.close()
