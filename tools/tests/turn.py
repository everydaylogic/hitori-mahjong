# iPhoneを横にしたときの案内: 出る・止まる・戻すと続く。iPadでは出ない
import json,subprocess
from playwright.sync_api import sync_playwright
SC=open('scen.js').read().split("const TEN=")[0]
def mk(x): return subprocess.check_output(['node','-e',SC+x+";G.ev=null;console.log(JSON.stringify(G))"]).decode().strip()
ok=0;ng=[]
def eq(n,a,b):
    global ok
    if a==b: ok+=1
    else: ng.append(f'{n}: {a!r} / 期待 {b!r}')
P={'width':390,'height':760};L={'width':844,'height':390}
with sync_playwright() as p:
    b=p.chromium.launch()
    def page(g=None,size=P,st={}):
        c=b.new_context(viewport=size,service_workers='block');s="if(!sessionStorage.x){sessionStorage.x=1;"
        if g:s+=f"localStorage.setItem('hitori-mahjong.game',{json.dumps(g)});"
        c.add_init_script(s+f"localStorage.setItem('hitori-mahjong.set',{json.dumps(json.dumps(dict(speed=2,**st)))})}}")
        pg=c.new_page();pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)));pg.goto('http://localhost:8123/')
        if g:pg.click('#title [data-a=resume]')
        pg.wait_for_timeout(200);return pg
    show=lambda pg:pg.locator('#turn').is_visible()
    gm=lambda pg:json.loads(pg.evaluate("localStorage.getItem('hitori-mahjong.game')"))
    n=lambda g:sum(len(q['river']) for q in g['P'])
    # 出る大きさ・出ない大きさ
    for name,w,h,e in [('iPad横',1080,810,False),('iPad横Safari',1080,736,False),('iPad縦',810,1080,False),('iPad半分',535,810,False),('iPad mini横',1133,744,False),('iPhone縦',390,760,False),('iPhone SE縦',375,553,False),('iPhone横',844,390,True),('iPhone Max横',956,440,True),('iPhone SE横',667,375,True)]:
        pg=page(size={'width':w,'height':h});eq(name,show(pg),e);eq(name+' エラー',pg.errs,[]);pg.context.close()
    # 相手の番に横にする → 止まる → 縦で続く
    g=mk("const G=mk({opts:{abort:false},h:['234m567m345p678s1z'],draws:'9p'});draw(G)")
    pg=page(g);pg.locator('#hand button:not(.gone):not(.hide)').last.click();pg.wait_for_timeout(120);pg.set_viewport_size(L);pg.wait_for_timeout(900);a=n(gm(pg));pg.wait_for_timeout(2000);eq('横の間は止まる',(show(pg),n(gm(pg))),(True,a))
    pg.set_viewport_size(P);pg.wait_for_timeout(3500);eq('縦で続く',(show(pg),n(gm(pg))>a),(False,True));eq('err',pg.errs,[]);pg.context.close()
    # 自分の番・鳴き待ち: 戻しても同じ場面のまま
    for name,x,sel in [('自分の番',"const G=mk({h:['234m567m345p678s1z'],draws:'9p'});draw(G)",'#btns [data-a=riichi]'),('鳴き待ち',"const G=mk({dealer:3,h:['234m567m345p55z66z'],draws:'5z'});draw(G);disc(G,'5z')",'#btns [data-a=ron],#btns [data-a=pon]')]:
        pg=page(mk(x));a=gm(pg);pg.set_viewport_size(L);pg.wait_for_timeout(700);pg.set_viewport_size(P);pg.wait_for_timeout(700);eq(name,(gm(pg)['P']==a['P'],pg.locator(sel).first.is_visible()),(True,True));eq('err',pg.errs,[]);pg.context.close()
    # 結果画面・メニューを開いたまま回しても、二重に進まない
    pg=page(mk("const G=mk({h:['234m567m345p678s1z'],draws:'1z'});draw(G)"));pg.click('#btns [data-a=tsumo]');pg.set_viewport_size(L);pg.wait_for_timeout(2500);pg.set_viewport_size(P);pg.wait_for_selector('#dlg [data-a=next]',timeout=5000);sc=gm(pg)['scores'];pg.set_viewport_size(L);pg.wait_for_timeout(300);pg.set_viewport_size(P);pg.wait_for_timeout(900);eq('点が二重に入らない',gm(pg)['scores'],sc)
    pg.click('#dlg [data-a=next]');pg.wait_for_timeout(500);eq('次の局は1つだけ進む',gm(pg)['honba'],1)
    pg.click('#menuB');pg.set_viewport_size(L);pg.wait_for_timeout(300);pg.set_viewport_size(P);pg.wait_for_timeout(700);eq('メニューは開いたまま',pg.locator('#dlg [data-a=close]').is_visible(),True);a=n(gm(pg));pg.wait_for_timeout(1500);eq('メニュー中は止まる',n(gm(pg)),a);eq('err',pg.errs,[]);pg.context.close()
    # 横のまま始めて、縦にする
    pg=page(size=L);pg.screenshot(path='turn.png');pg.set_viewport_size(P);pg.wait_for_timeout(200);pg.click('#title [data-a=neu]');pg.wait_for_timeout(1500);eq('縦にしてから始められる',pg.locator('#hand button').first.is_visible(),True);eq('err',pg.errs,[]);pg.context.close()
    b.close()
print('合格',ok,'不合格',len(ng));[print('×',x) for x in ng]
