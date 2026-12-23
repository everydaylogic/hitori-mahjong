# 閉じて開き直したとき: 画面の大きさが変わった合図(resize)が届かなくても、牌が重ならないか
import json,subprocess
from playwright.sync_api import sync_playwright
js='''const MJ=require('../engine.js');let sd=5;Math.random=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};for(;;){const G=MJ.newGame({level:1});G.auto=true;let ok=0;for(let i=0;i<900&&G.phase!=='handEnd';i++){MJ.step(G);if(G.phase==='act'&&G.turn===0&&MJ.remaining(G)<37&&MJ.remaining(G)>30&&G.P[0].drawn>=0&&G.P[0].melds.length===2&&G.P[2].riichi){ok=1;break}}if(ok){G.auto=false;G.ev=null;console.log(JSON.stringify(G));break}}'''
g=subprocess.check_output(['node','-e',js]).decode().strip()
Q='''()=>{const b=s=>{const e=[...document.querySelectorAll(s)].map(x=>x.getBoundingClientRect());return [Math.min(...e.map(r=>r.top)),Math.max(...e.map(r=>r.bottom))]};const a=b('#r2 .t'),i=b('#info'),c=b('#r0 .t');return [a[1]<=i[0]+1&&i[1]<=c[0]+1,getComputedStyle(document.documentElement).getPropertyValue('--rw')]}'''
ok=ng=0
with sync_playwright() as p:
    b=p.chromium.launch()
    for nm,a,z in (('縦の高さ→横',(1180,1136),(1180,776)),('縦→横',(820,1136),(1180,776)),('横→縦',(1180,776),(820,1136)),('iPad第7世代',(1080,1040),(1080,790))):
        for st in (dict(felt='olive',spos='center',turned=True,far=True,solid=True,vol=0),dict(vol=0)):
            want=None
            for case in ('ふつう','合図なし','裏で変わって戻る','戻った後に遅れて変わる'):
                c=b.new_context(viewport=dict(width=a[0],height=a[1]),service_workers='block');old='裏' in case or '遅れて' in case # 見張り(ResizeObserver)が働かない場合も試す
                c.add_init_script(f"localStorage.setItem('hitori-mahjong.game',{json.dumps(g)});localStorage.setItem('hitori-mahjong.set',{json.dumps(json.dumps(st))});window.__b=0;for(const n of ['resize','orientationchange'])window.addEventListener(n,e=>{{if(window.__b)e.stopImmediatePropagation()}},true);if({int(old)})window.ResizeObserver=undefined")
                pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.goto('http://localhost:8123/');pg.click('#title [data-a=resume]');pg.wait_for_timeout(250)
                if case!='ふつう':pg.evaluate('window.__b=1')
                back="document.dispatchEvent(new Event('visibilitychange'))"
                if '遅れて' in case:pg.evaluate(back);pg.wait_for_timeout(100)
                pg.set_viewport_size(dict(width=z[0],height=z[1]))
                if '裏' in case:pg.evaluate(back)
                pg.wait_for_timeout(1500 if old else 400);r=pg.evaluate(Q);want=want or r[1]
                good=r[0] and r[1]==want and not er;ok+=good;ng+=not good
                if not good:print('×',nm,case,'立体' if st.get('solid') else '平ら',r,want,er)
                c.close()
    b.close()
print('合格',ok,'不合格',ng)
