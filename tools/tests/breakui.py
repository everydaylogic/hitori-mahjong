# 極端な場面を作り、はみ出し・重なり・文字の切れを探す
import json,subprocess
from playwright.sync_api import sync_playwright
SC=open('scen.js').read().split("const TEN=")[0]
def mk(x): return subprocess.check_output(['node','-e',SC+x+";G.ev=null;console.log(JSON.stringify(G))"]).decode().strip()
CASES={
 '大きい点とマイナス':mk("const G=mk({scores:[123400,-45600,-2800,25000],honba:12,sticks:9,h:['234m567m345p678s1z'],draws:'9p'});G.round=1;G.kyoku=3;G.P[1].riichi=1;G.P[3].riichi=2;draw(G)"),
 '役がとても多いあがり':mk("const G=mk({opts:{red:true},scores:[25000,25000,25000,25000],honba:8,sticks:3,dora:'1m1m1m1m',h:['2233445566778m'],draws:'8m'});G.kans=3;draw(G);MJ.act(G,{k:'tsumo'})"),
 'ダブロン2人とも役満級':mk("const G=mk({dealer:3,scores:[1000,25000,25000,49000],h:['19m19p19s1234567z',null,'19m19p19s1234567z'],draws:'1m'});draw(G);disc(G,'1m');MJ.answer(G,{k:'ron'});MJ.step(G)"),
 '4人テンパイ流局':mk("const G=mk({h:['234m567m345p678s1z','234m567p345s678p2z','456m567p345s678m3z','456m345p234s567s4z']});G.P.forEach(p=>p.river=[{id:20,c:false}]);G.pos=122;G.phase='draw';MJ.step(G)"),
 '終局マイナス':mk("const G=mk({dealer:3,scores:[-12300,98700,3200,30400]});G.P.forEach(p=>p.river=[{id:20,c:false}]);G.pos=122;G.phase='draw';MJ.step(G);MJ.nextHand(G)"),
}
CHK=open('ui1.py').read().split("CHK='''")[1].split("'''")[0]
TXT="""()=>{const o=[];document.querySelectorAll('#game *,#dlg *').forEach(e=>{if(!e.offsetParent||!e.children.length&&!e.textContent.trim())return;const cs=getComputedStyle(e);if(cs.overflowX==='auto'||cs.overflowY==='auto')return;if(e.scrollWidth>e.clientWidth+2&&e.clientWidth>0&&!e.closest('#hand,.river,.opp'))o.push('文字が切れる '+(e.id||e.className||e.tagName)+' '+e.textContent.trim().slice(0,20))});
const c=document.querySelector('#dlg:not(.hide) .card');if(c){const r=c.getBoundingClientRect();if(r.right>innerWidth+1||r.bottom>innerHeight+1)o.push('結果がはみ出す');const f=document.querySelector('#dlg .foot button');if(f&&f.getBoundingClientRect().bottom>innerHeight)o.push('ボタンが画面外')}return [...new Set(o)]}"""
sizes=[('iPad横',1080,810),('iPad縦',810,1080),('iPad横Safari',1080,736),('iPhone',390,760),('iPhone横',844,390)]
looks=[{},{'spos':'center','turned':True,'far':True,'solid':True,'felt':'olive'}]
bad=0;n=0
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,g in CASES.items():
        for lk in looks:
            for sn,w,h in sizes:
                c=b.new_context(viewport={'width':w,'height':h},service_workers='block');c.add_init_script(f"if(!sessionStorage.x){{sessionStorage.x=1;localStorage.setItem('hitori-mahjong.game',{json.dumps(g)});localStorage.setItem('hitori-mahjong.set',{json.dumps(json.dumps(lk))})}}")
                pg=c.new_page();e=[];pg.on('pageerror',lambda x:e.append(str(x)));pg.goto('http://localhost:8123/')
                if pg.locator('#title [data-a=resume]').count():pg.click('#title [data-a=resume]')
                else:
                    g2=json.loads(g);pg.evaluate("g=>{localStorage.setItem('hitori-mahjong.game',JSON.stringify(g))}",dict(g2,phase='handEnd',result=g2.get('result') or {'k':'abort','name':'x','delta':[0]*4,'before':[0]*4,'tenpai':[],'renchan':True,'honba':0,'dora':[]}))
                    pg.reload();pg.click('#title [data-a=resume]');pg.wait_for_timeout(200);pg.evaluate("document.querySelector('#dlg [data-a=next]')&&document.querySelector('#dlg [data-a=next]').click()")
                pg.wait_for_timeout(300);x=[i for i in pg.evaluate(CHK) if not i.startswith('menuB')] if pg.locator('#dlg.hide').count() else []
                x+=pg.evaluate(TXT);n+=1
                tag=f"{name}_{'新' if lk else '標準'}_{sn}"
                if x or e:bad+=1;print('×',tag,x,e);pg.screenshot(path=f'b_{tag}.png')
                elif sn=='iPad横' and lk:pg.screenshot(path=f'b_{tag}.png')
                c.close()
    b.close()
print('確認',n,'問題',bad)
