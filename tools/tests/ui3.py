import json,subprocess
from playwright.sync_api import sync_playwright
SC=open('scen.js').read().split("const TEN=")[0]
ok=0;ng=[]
def eq(n,a,b):
    global ok
    if a==b: ok+=1
    else: ng.append(f'{n}: {a!r} / 期待 {b!r}')
js='''const MJ=require('../engine.js');for(;;){const G=MJ.newGame({level:1});G.auto=true;let ok=0;for(let i=0;i<900&&G.phase!=='handEnd';i++){MJ.step(G);if(G.phase==='act'&&G.turn===0&&G.P[0].waits.length&&!G.P[0].melds.length&&!G.P[0].riichi&&MJ.remaining(G)<30&&G.P[3].riichi&&G.P[0].drawn>=0&&MJ.acts(G).riichi.length){ok=1;break}}if(ok){G.auto=false;G.ev=null;console.log(JSON.stringify(G));break}}'''
g=subprocess.check_output(['node','-e',js]).decode().strip()
SPY="""{const A=window.AudioContext;window.__v=[];const o=A.prototype.createGain;A.prototype.createGain=function(){const g=o.call(this);window.__n=(window.__n||0)+1;if(!window.__m)window.__m=g;return g}}"""
with sync_playwright() as p:
    b=p.chromium.launch()
    def page(setv,w=1080,h=790,game=g):
        c=b.new_context(viewport={'width':w,'height':h},service_workers='block');c.add_init_script(SPY+f"if(!sessionStorage.x){{sessionStorage.x=1;{'localStorage.setItem(%r,%s);'%('hitori-mahjong.game',json.dumps(game)) if game else ''}localStorage.setItem('hitori-mahjong.set',{json.dumps(json.dumps(setv))})}}")
        pg=c.new_page();pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)));pg.goto('http://localhost:8123/');
        if game: pg.click('#title [data-a=resume]');pg.wait_for_timeout(200)
        return pg
    S=lambda pg:json.loads(pg.evaluate("localStorage.getItem('hitori-mahjong.set')"))
    # 対局中に切り替えてその場で反映・対局は変わらない
    pg=page({});g0=pg.evaluate("localStorage.getItem('hitori-mahjong.game')")
    eq('最初は今まで通り',pg.evaluate("[document.documentElement.className,document.querySelector('#info').className,document.querySelectorAll('.lay').length,document.querySelector('#p1').innerText.includes('0')]"),['','',0,True])
    n=pg.evaluate("document.querySelectorAll('#r1 .t,#r3 .t').length")
    pg.click('#menuB');pg.click('#dlg [data-a=settings]');pg.click('#dlg [data-s=spos][data-i="1"]');pg.click('#dlg [data-s=turned][data-i="1"]');pg.click('#dlg [data-s=solid][data-i="1"]')
    eq('その場で切り替わる',pg.evaluate("[document.documentElement.className,document.querySelector('#info').className,document.querySelectorAll('.lay').length,document.querySelectorAll('#info .s').length]"),['solid','ctr',n,4])
    sc=json.loads(g)['scores'];eq('中央の点の並び(向かい,左,右,自分)',pg.evaluate("[...document.querySelectorAll('#info .s')].map(e=>+e.textContent)"),[sc[2],sc[3],sc[1],sc[0]])
    pg.click('#dlg [data-a=up]');pg.click('#dlg [data-a=close]');pg.wait_for_timeout(200);eq('対局は変わらない',pg.evaluate("localStorage.getItem('hitori-mahjong.game')"),g0);pg.screenshot(path='v_land.png')
    pg.click('#btns [data-a=riichi]');pg.screenshot(path='v_riichi.png');pg.reload();eq('次に開いても保持',pg.evaluate("document.documentElement.className"),'solid');eq('err',pg.errs,[]);pg.context.close()
    # 捨て牌の順番が正しい
    G=json.loads(g);pg=page({'turned':True});
    for q in (1,3):
        want=[r['id'] for r in G['P'][q]['river'] if not r['c']]
        got=pg.evaluate("q=>[...document.querySelectorAll('#r'+q+' .c')].map(c=>{const a=[...c.children].map(e=>{const r=e.getBoundingClientRect();return [r.top,r.left,'#'+(e.matches('.t')?e:e.querySelector('.t')).className.match(/f(r?\\d+)/)[0]]});a.sort((x,y)=>x[0]-y[0]);return a})",q)
        cols=sorted(got,key=lambda c:c[0][1],reverse=(q==3));seq=[]
        for c in cols: seq+=[x[2] for x in (c if q==3 else c[::-1])]
        eq(f'並び順 {q}',seq,['#f%d'%(i>>2) for i in want])
    pg.context.close()
    # 向かいの捨て牌: 右→左、下の段→上の段、逆さま
    G2=json.loads(g);ids=[i for i in range(136)][:24];G2['P'][2]['river']=[{'id':i*5%136,'r':k==4,'tg':False,'c':k==7} for k,i in enumerate(ids)];G2['last']={'id':G2['P'][2]['river'][-1]['id'],'from':2}
    for far in (False,True):
        pg=page({'far':far,'solid':True},game=json.dumps(G2));want=['#f%d'%((r['id'])>>2) for r in G2['P'][2]['river'] if not r['c']]
        got=pg.evaluate("()=>[...document.querySelectorAll('#r2 > *')].map(e=>{const r=e.getBoundingClientRect(),t=e.matches('.t')?e:e.querySelector('.t');return [Math.round(r.bottom/20),r.left,'#'+(e.matches('.t')?e:e.querySelector('.t')).className.match(/f(r?\\d+)/)[0],getComputedStyle(t).transform]})")
        rows=sorted({x[0] for x in got},reverse=far);seq=[x[2] for y in rows for x in sorted((z for z in got if z[0]==y),key=lambda z:z[1],reverse=far)]
        eq(f'向かいの並び 向こう向き={far}',seq,want);eq('逆さま',[got[0][3].startswith('matrix(-1'),got[4][3].startswith('matrix(0, 1')],[far,far]);eq('err',pg.errs,[])
        pg.screenshot(path=f'v_far{int(far)}.png');pg.context.close()
    pg=page({});pg.click('#menuB');pg.click('#dlg [data-a=settings]');pg.click('#dlg [data-s=far][data-i="1"]');eq('その場で反転',pg.evaluate("document.querySelector('#r2').classList.contains('far')"),True);pg.click('#dlg [data-a=reset]');pg.click('#dlg [data-a=yes]');eq('初期化で戻る',pg.evaluate("document.querySelector('#r2').classList.contains('far')"),False);pg.context.close()
    # 音量
    for v,x in ((0,0),(1,.35),(2,1),(3,2.4)):
        pg=page({'vol':1 if v!=1 else 2});pg.click('#menuB');pg.click('#dlg [data-a=settings]');pg.click(f'#dlg [data-s=vol][data-i="{v}"]');pg.wait_for_timeout(150);eq(f'音量{v}',(round(pg.evaluate('__m.gain.value'),2),S(pg)['vol']),(x,v));eq('err',pg.errs,[]);pg.context.close()
    pg=page({'vol':3});pg.click('#menuB');eq('消音ボタン',pg.inner_text('#dlg [data-a=mute]'),'音を消す');pg.click('#dlg [data-a=mute]');eq('消えた',(pg.evaluate('__m.gain.value'),S(pg)['vol'],pg.inner_text('#dlg [data-a=mute]')),(0,0,'音を出す'))
    pg.click('#dlg [data-a=close]');a=pg.evaluate('__n');pg.locator('#hand button').last.click();pg.wait_for_timeout(900);eq('消音中は音を作らない',pg.evaluate('__n'),a)
    pg.reload();pg.click('#title [data-a=resume]');pg.wait_for_timeout(1500)
    if pg.locator('#dlg [data-a=next]').count(): pg.click('#dlg [data-a=next]');pg.wait_for_timeout(300)
    pg.click('#menuB');eq('開き直しても消音',pg.inner_text('#dlg [data-a=mute]'),'音を出す');pg.click('#dlg [data-a=mute]');eq('元の大きさに戻る',S(pg)['vol'],3);pg.wait_for_timeout(100);pg.screenshot(path='v_menu.png');eq('err',pg.errs,[]);pg.context.close()
    for old,new in ((False,0),(True,2)):
        pg=page({'sound':old});pg.click('#menuB');eq(f'前の版の音 {old}',pg.inner_text('#dlg [data-a=mute]'),'音を消す' if new else '音を出す');pg.context.close()
    pg=page({'solid':True,'spos':'center','turned':True});pg.click('#menuB');pg.click('#dlg [data-a=settings]');pg.click('#dlg [data-a=reset]');pg.click('#dlg [data-a=yes]');eq('初期化で見た目も戻る',pg.evaluate("[document.documentElement.className,document.querySelector('#info').className,document.querySelectorAll('.lay').length]"),['','',0]);pg.context.close()
    pg=page({'solid':True,'spos':'center','turned':True,'far':True},810,1060);pg.screenshot(path='v_port.png');pg.context.close()
    b.close()
print('合格',ok,'不合格',len(ng));[print('×',x) for x in ng]
from PIL import Image
l=[Image.open(f'v_{n}.png') for n in ['far1','port']]
W=sum(i.width for i in l)+40;c=Image.new('RGB',(W,1060),'white');x=0
for i in l:c.paste(i,(x,0));x+=i.width+20
c.save('v_all.png')
