# でたらめ操作テスト: 見えているボタンを無作為に押し、回転・再読込・設定変更・裏に回す を混ぜて、画面と中身を照合する
import json,random,sys,time
from playwright.sync_api import sync_playwright
seed=int(sys.argv[1]);dur=int(sys.argv[2]);url=sys.argv[3] if len(sys.argv)>3 else 'http://localhost:8123/'
R=random.Random(seed)
CHK="""()=>{const o=[],q=s=>document.querySelector(s),vis=e=>e&&e.offsetParent!==null;let g;try{g=JSON.parse(localStorage.getItem('hitori-mahjong.game'))}catch(e){return ['保存が読めない']}
const ti=!q('#title').classList.contains('hide'),dl=!q('#dlg').classList.contains('hide'),ga=!q('#game').classList.contains('hide');
if(!ti&&!ga&&!dl)o.push('何も表示されていない');if(ti&&ga)o.push('はじめの画面と対局が同時');if(dl&&!q('#dlg .foot button'))o.push('ボタンのない窓');
if(ga&&g&&g.phase!=='gameEnd'){const p=g.P[0],set=JSON.parse(localStorage.getItem('hitori-mahjong.set')||'{}');
 const hand=[...document.querySelectorAll('#hand > button')].filter(b=>vis(b)&&!b.classList.contains('gone')&&!b.classList.contains('hide'));
 const want=p.hand.concat(p.drawn>=0?[p.drawn]:[]);
 if(hand.map(b=>+b.dataset.t).join()!==want.join())o.push('手牌の並び '+hand.map(b=>b.dataset.t)+' / '+want);
 const nm=i=>g.opts.red&&(i===16||i===52||i===88)?'fr'+((i>>2)/9|0):'f'+(i>>2);
 hand.forEach(b=>{const c=b.querySelector('.t').className.split(' ')[1];if(c!==nm(+b.dataset.t))o.push('手牌の絵 '+b.dataset.t+' '+c)});
 for(let k=0;k<4;k++){const a=[...document.querySelectorAll('#r'+k+' .t')].map(e=>e.className.match(/ (fr?\\d+)/)[1]).sort().join(),w=g.P[k].river.filter(r=>!r.c).map(r=>nm(r.id)).sort().join();if(a!==w)o.push('捨て牌'+k)}
 const ct=set.spos==='center'&&innerHeight>=520;const sc=ct?[...document.querySelectorAll('#info .s')].map(e=>+e.textContent):null;if(sc&&sc.length&&sc.join()!==[g.scores[2],g.scores[3],g.scores[1],g.scores[0]].join())o.push('点数 '+sc);
 const sum=g.scores.reduce((a,b)=>a+b)+g.sticks*1000;if(sum!==100000)o.push('点の合計 '+sum);
 const bs=[...document.querySelectorAll('#btns [data-a]')].map(b=>b.dataset.a);
 if(!dl&&g.phase==='claim'&&g.ask&&!bs.includes('pick')){const e=[];if(g.ask.chi.length)e.push('chi');if(g.ask.pon.length)e.push('pon');if(g.ask.kan)e.push('mkan');if(g.ask.ron)e.push('ron');e.push('pass');if(bs.join()!==e.join())o.push('鳴きボタン '+bs+' / '+e)}
 if(g.phase!=='claim'&&(bs.includes('pass')||bs.includes('ron')))o.push('場面に合わないボタン '+g.phase+' '+bs)}
return o}"""
n=0;bad={};cnt={}
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1080,'height':790},service_workers='block');pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.add_init_script("{const s=setTimeout;window.setTimeout=(f,d,...a)=>s(f,(d||0)/12,...a);const o=Date.now,t0=o();Date.now=()=>t0+(o()-t0)*12}")
    pg.goto(url);t0=time.time();log=[];still=0;prev=None
    while time.time()-t0<dur:
        x=R.random();a=''
        if x<.012: pg.set_viewport_size(R.choice([{'width':1080,'height':790},{'width':810,'height':1060},{'width':535,'height':790},{'width':390,'height':760}]));a='回転'
        elif x<.022: pg.reload();a='再読込'
        elif x<.03: pg.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'));Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))");a='裏に回す'
        else:
            a=pg.evaluate("""([r1,r2])=>{const D=document.getElementById('dlg'),T=document.getElementById('title');const root=!D.classList.contains('hide')?D:!T.classList.contains('hide')?T:document.getElementById('game');
              let L=[...root.querySelectorAll('button')].filter(b=>b.offsetParent&&!b.classList.contains('gone'));if(!L.length)return '';
              const W=b=>{const a=b.dataset.a,s=b.dataset.s;if(a==='menu')return .35;if(a==='nocall')return .5;if(s)return .12;if(a==='home')return .3;if(a==='neu')return .3;if(a==='reset')return .1;if(['tsumo','ron','riichi','next','pick','kan','mkan'].includes(a))return 6;if(['pon','chi','pass','close','up','yes','no','back','resume'].includes(a))return 2;if(b.dataset.t)return 1;return 1};
              const w=L.map(W),t=w.reduce((x,y)=>x+y,0);let k=r1*t,i=0;while(k>w[i]&&i<L.length-1){k-=w[i];i++}const e=L[i];const d=(e.dataset.a||e.dataset.s||'牌');e.click();if(r2<.06)e.click();return d}""",[R.random(),R.random()])
        cnt[a]=cnt.get(a,0)+1;log.append(a);n+=1
        if R.random()<.5: pg.wait_for_timeout(R.choice([1,8,30]))
        for m in pg.evaluate(CHK):
            k=m.split(' ')[0];bad.setdefault(k,[0,m,log[-8:]]);bad[k][0]+=1
    pg.wait_for_timeout(300);b.close()
print('種',seed,'操作',n,'エラー',sorted(set(errs)),'食い違い',{k:v for k,v in bad.items()} or 'なし');print(sorted(cnt.items(),key=lambda x:-x[1])[:24])
