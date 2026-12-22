import json,subprocess
from playwright.sync_api import sync_playwright
# 極端な場面: 全員4枚組多数+長い河+ドラ5枚+リーチ+役なし待ち
js=r'''const MJ=require('../engine.js');const out={};
function base(){const G=MJ.newGame({red:true,level:1});G.ev=null;return G}
{const G=base();let n=0;const t=()=>n++%136;const K=(k,f)=>{const a=t()&~3;n+=3;const ids=[a,a+1,a+2,a+3].map(x=>x%136);return{k,t:ids[0]>>2,ids,from:f,got:ids[0]}};
 for(let q=0;q<4;q++){const p=G.P[q];p.melds=q===2?[]:[K('minkan',(q+1)%4),K('kakan',(q+2)%4),K('kakan',(q+3)%4)];p.hand=p.hand.slice(0,q===2?13:4);p.river=Array.from({length:q===0?20:21},(_,i)=>({id:t(),r:i===9&&q===2,tg:false,c:false}));if(q)p.riichi=q===2?1:0;p.waits=[]}
 G.P[0].waits=[0,3,6,9,12,15,18,21,24];G.kans=4;G.sticks=3;G.honba=12;G.pos=114;G.round=1;G.scores=[112300,-1200,108900,25000];G.phase='act';G.turn=0;G.P[0].drawn=77;G.anyCall=true;out.extreme=G}
console.log(JSON.stringify(out))'''
st=json.loads(subprocess.check_output(['node','-e',js]))
CHK='''()=>{const V={w:innerWidth,h:innerHeight},R=[],o=[];const ids=['menuB','p0','p1','p2','p3','sub','info'];const add=(n,e)=>{const r=e.getBoundingClientRect();if(r.width&&r.height)R.push([n,r])};
ids.forEach(i=>add(i,document.getElementById(i).firstElementChild&&i[0]==='p'?document.getElementById(i).firstElementChild:document.getElementById(i)));
const u=(n,s)=>{const e=[...document.querySelectorAll(s)].map(x=>x.getBoundingClientRect()).filter(r=>r.width);if(e.length)R.push([n,{left:Math.min(...e.map(r=>r.left)),top:Math.min(...e.map(r=>r.top)),right:Math.max(...e.map(r=>r.right)),bottom:Math.max(...e.map(r=>r.bottom))}])};
for(const q of [0,1,2,3]){u('r'+q,'#r'+q+' .t');if(q)u('o'+q,'#o'+q+' .t,#o'+q+' .back')}u('hand','#hand .t');u('btns','#btns button');
R.forEach(([n,r])=>{if(r.left<-1||r.top<-1||r.right>V.w+1||r.bottom>V.h+1)o.push(n+'はみ出し')});
for(let i=0;i<R.length;i++)for(let j=i+1;j<R.length;j++){const a=R[i][1],b=R[j][1];const x=Math.min(a.right,b.right)-Math.max(a.left,b.left),y=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(x>3&&y>3)o.push(R[i][0]+'×'+R[j][0]+' '+Math.round(x)+'x'+Math.round(y))}
return o}'''
sizes=[('iPad横',1080,810),('iPad横Safari',1080,736),('iPad縦',810,1080),('iPad縦Safari',810,1006),('iPad横半分',535,810),('iPad横2/3',695,810),('iPad大',1366,1024),('iPhone',390,760),('iPhone小',375,600),('iPhone横',844,390)]
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,w,h in sizes:
        for opt in [dict(spos=a,turned=x,solid=y,far=z) for a in ('plate','center') for x in (False,True) for y in (False,True) for z in (False,True)]:
            kind='extreme'
            c=b.new_context(viewport={'width':w,'height':h},service_workers='block');c.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hitori-mahjong.game',%s);localStorage.setItem('hitori-mahjong.set',%s)}"%(json.dumps(json.dumps(st[kind])),json.dumps(json.dumps(opt))))
            pg=c.new_page();e=[];pg.on('pageerror',lambda x:e.append(str(x)));pg.goto('http://localhost:8123/');pg.click('[data-a=resume]');pg.wait_for_timeout(250)
            tag=''.join('1' if v in (True,'center') else '0' for v in opt.values());pg.screenshot(path=f'u_{w}x{h}_{tag}.png');x=pg.evaluate(CHK);tot=globals().get('tot',0)+1
            if x or e:print(n,w,h,tag,x,e)
            c.close()
    b.close()
print('確認',tot)
