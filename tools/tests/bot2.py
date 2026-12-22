import sys
from playwright.sync_api import sync_playwright
BOT="""()=>{const q=s=>document.querySelector(s);const D=document.getElementById('dlg');const z=window.__s=window.__s||{};const hit=(k,e)=>{z[k]=(z[k]||0)+1;e.click();return k};
 if(!D.classList.contains('hide')){const t=D.innerText;if(q('#dlg [data-a=neu]'))return 'END '+t.slice(0,20);const e=q('#dlg [data-a=next]')||q('#dlg [data-a=yes]');if(e){if(/流局|ノーテン|九種/.test(t))z.draw=(z.draw||0)+1;if(/あなたのツモ|あなたのロン/.test(t))z.mywin=(z.mywin||0)+1;return hit('dlg',e)}return 'dlg?'}
 if(q('#btns .pick'))return hit('pick',q('#btns .pick'));
 for(const a of ['tsumo','ron','kyushu','mkan','kan','riichi','pon','chi'])if(q('#btns [data-a='+a+']')){if(window.__hold===a){window.__hold=null;return 'HOLD'}if((a==='pon'||a==='chi')&&Math.random()<.93)return hit('pass',q('#btns [data-a=pass]'));if(a==='riichi'&&Math.random()<.2)continue;return hit(a,q('#btns [data-a='+a+']'))}
 if(q('#btns [data-a=throw]'))return hit('throw',q('#btns [data-a=throw]'));
 const ok=[...document.querySelectorAll('#hand button.ok')];if(ok.length)return hit('rtile',ok[0]);
 const on=q('#p0 .plate.on');const t=[...document.querySelectorAll('#hand button:not(.off):not(.gone):not(.hide)')];if(on&&t.length){const G=JSON.parse(localStorage.getItem('hitori-mahjong.game')),P=G.P[0],ids=t.map(x=>+x.dataset.t),all=P.hand.concat(P.drawn>=0?[P.drawn]:[]);let b=0,bs=99;ids.forEach((id,i)=>{const c=MJ.counts(all);c[id>>2]--;let s=MJ.shanten(c,P.melds.length);let u=0;for(let k=0;k<34;k++){c[k]++;if(MJ.shanten(c,P.melds.length)<s)u++;c[k]--}s-=u/100;if(s<bs){bs=s;b=i}});return hit('d',t[b])}return ''}"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1080,'height':790},has_touch=True);pg=c.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.add_init_script("{const o=Date.now,t0=o();Date.now=()=>t0+(o()-t0)*20;const s=setTimeout;window.setTimeout=(f,d,...a)=>s(f,(d||0)/15,...a)}")
    pg.goto('http://localhost:8123/');pg.evaluate("navigator.serviceWorker.ready.then(()=>1)");pg.wait_for_timeout(300)
    pg.evaluate("localStorage.setItem('hitori-mahjong.set',JSON.stringify({speed:2,red:true,level:0,length:'east',spos:'center',turned:true,far:true,solid:true,vol:3}))")
    c.set_offline(True)
    pg.reload();pg.wait_for_timeout(300);print('offline title:',pg.inner_text('#off'))
    holds=['riichi','pon','chi'];hi=0
    pg.click('[data-a=neu]');ends=0;idle=0;tot={};k=0
    pg.evaluate("window.__hold='riichi'")
    while ends<int(sys.argv[1]):
        k+=1;pg.wait_for_timeout(8);r=pg.evaluate(BOT)
        idle=idle+1 if r in('','dlg?') else 0
        if idle>400: pg.screenshot(path='s_stuck.png');print('STUCK',r,pg.evaluate("localStorage.getItem('hitori-mahjong.game')")[:0]);break
        if r=='HOLD':
            pg.wait_for_timeout(150);nm=holds[hi]
            if nm=='riichi': pg.click('#btns [data-a=riichi]');pg.wait_for_timeout(100)
            pg.screenshot(path=f's_hold_{nm}.png');hi+=1
            if nm=='riichi':pg.click('#btns [data-a=back]')
            if hi<len(holds):pg.evaluate(f"window.__hold='{holds[hi]}'")
        if r.startswith('END'):
            ends+=1;print(r.replace('\n',' '));
            if ends==1:pg.screenshot(path='s_end.png')
            pg.wait_for_timeout(60);pg.evaluate("document.querySelector('#dlg [data-a=neu]').click()")
        if k%900==0: # 途中で閉じて開き直す
            s=pg.evaluate('window.__s')or{}
            for a,v in s.items():tot[a]=tot.get(a,0)+v
            h=pg.evaluate("window.__hold||null");pg.reload();pg.wait_for_timeout(80)
            x='[data-a=resume]'
            if pg.query_selector(x):pg.click(x);tot['resume']=tot.get('resume',0)+1
            else:pg.click('[data-a=neu]')
            if h:pg.evaluate(f"window.__hold='{h}'")
    for a,v in (pg.evaluate('window.__s')or{}).items():tot[a]=tot.get(a,0)+v
    print('errors',errs,tot,'overflow',pg.evaluate("[...document.querySelectorAll('#hand,#bar,#table')].map(e=>e.scrollWidth-e.clientWidth)"))
    b.close()
