from playwright.sync_api import sync_playwright
import json,subprocess
SC=open('scen.js').read().split("const TEN=")[0]
g=subprocess.check_output(['node','-e',SC+"const G=mk({h:['234m567m345p678s1z'],draws:'9p'});draw(G);G.ev=null;console.log(JSON.stringify(G))"]).decode().strip()
ok=0;ng=[]
def eq(n,a,b):
    global ok
    if a==b: ok+=1
    else: ng.append(f'{n}: {a!r} / 期待 {b!r}')
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1080,'height':790},has_touch=True,service_workers='block');c.add_init_script(f"if(!sessionStorage.x){{sessionStorage.x=1;localStorage.setItem('hitori-mahjong.game',{json.dumps(g)});localStorage.setItem('hitori-mahjong.set','{{\"tap\":2}}')}}")
    pg=c.new_page();e=[];pg.on('pageerror',lambda x:e.append(str(x)));pg.goto('http://localhost:8123/');pg.click('#title [data-a=resume]');pg.wait_for_timeout(300)
    T=lambda s:pg.evaluate("s=>getComputedStyle(document.querySelector(s)).transform",s)
    bt=pg.locator('#hand button').nth(2);bx=bt.bounding_box();pg.mouse.move(bx['x']+20,bx['y']+40);pg.mouse.down();pg.wait_for_timeout(150)
    eq('押している間に沈む',T('#hand button:nth-child(3) .t'),'matrix(1, 0, 0, 1, 0, 4)');eq('まだ捨てない',json.loads(pg.evaluate("localStorage.getItem('hitori-mahjong.game')"))['P'][0]['river'],[])
    pg.mouse.up();pg.wait_for_timeout(150);eq('離すと持ち上がる',pg.locator('#hand button.sel').count(),1)
    pg.mouse.move(5,5);pg.wait_for_timeout(150);eq('持ち上げ中',T('#hand button.sel .t'),'none')
    pg.click('#menuB');pg.click('#dlg [data-a=settings]');s='#dlg [data-s=speed][data-i="2"]';pg.locator(s).scroll_into_view_if_needed();pg.wait_for_timeout(100);x=pg.locator(s).bounding_box();pg.mouse.move(x['x']+10,x['y']+10);pg.mouse.down();pg.wait_for_timeout(150)
    print(pg.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);return [e.tagName,e.className,e.dataset.s,e.matches(':active')]}",[x['x']+10,x['y']+10]));eq('設定ボタンも押した瞬間に色が変わる',pg.evaluate("s=>getComputedStyle(document.querySelector(s)).backgroundColor",s),'rgb(228, 218, 180)');pg.mouse.up()
    eq('overscroll',pg.evaluate("[getComputedStyle(document.body).overscrollBehaviorY,getComputedStyle(document.querySelector('#dlg .body')).overscrollBehaviorY]"),['none','contain'])
    eq('エラー',e,[]);b.close()
print('合格',ok,'不合格',len(ng));[print('×',x) for x in ng]
