const MJ=require('../engine.js'),fs=require('fs');let seed=+process.argv[3]||1;
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const R=rng(seed);const b=()=>R()<.5;const bad={},note=(k,G,x)=>{bad[k]=bad[k]||[];if(bad[k].length<2)bad[k].push((x||'')+' '+JSON.stringify({P:G.P,last:G.last,turn:G.turn,phase:G.phase,opts:G.opts}).slice(0,900));bad[k].n=(bad[k].n||0)+1};
// 審判: エンジンとは別の方法で「あがりの形」を判定
const T=i=>i>>2;
function complete(c){const n=c.reduce((a,x)=>a+x,0);if(n===14){if(c.filter(x=>x===2).length===7)return true;const Y=[0,8,9,17,18,26,27,28,29,30,31,32,33];if(Y.every(t=>c[t]>0)&&Y.reduce((x,t)=>x+c[t],0)===14)return true}
 const a=c.slice();const rm=()=>{const i=a.findIndex(x=>x>0);if(i<0)return true;if(a[i]>=3){a[i]-=3;const r=rm();a[i]+=3;if(r)return true}if(i<27&&i%9<7&&a[i+1]>0&&a[i+2]>0){a[i]--;a[i+1]--;a[i+2]--;const r=rm();a[i]++;a[i+1]++;a[i+2]++;if(r)return true}return false};
 for(let j=0;j<34;j++)if(a[j]>=2){a[j]-=2;const r=rm();a[j]+=2;if(r)return true}return false}
const cnt=ids=>{const c=Array(34).fill(0);ids.forEach(i=>c[T(i)]++);return c};
const own=p=>cnt(p.hand.concat(...p.melds.map(m=>m.ids)));
function waits(p){const c=cnt(p.hand),o=own(p),w=[];for(let t=0;t<34;t++)if(o[t]<4){c[t]++;if(complete(c))w.push(t);c[t]--}return w}
const st={games:0,hands:0,ron:0,tsumo:0,asks:0,peek:0,furi:0,opts:0},wins=[];
const N=+process.argv[2];
for(let g=0;g<N;g++){Math.random=rng(Math.floor(R()*1e9));
 const o={length:b()?'east':'half',level:Math.floor(R()*3)};['kuitan','red','ippatsu','tobi','doubleRon','tenpaiRenchan','abort','extend','kiriage','nagashi'].forEach(k=>o[k]=b());
 let G=MJ.newGame(o),steps=0,miss=[false,false,false,false],perm=[false,false,false,false];const style=R();
 while(G.phase!=='gameEnd'){
  if(++steps>30000){note('終わらない',G);break}
  if(steps%50===0)G=JSON.parse(JSON.stringify(G)); // 保存→再開
  if(G.phase==='handEnd'){st.hands++;const X=G.result;miss=[false,false,false,false];perm=[false,false,false,false];
   if(G.scores.reduce((a,x)=>a+x,0)+G.sticks*1000!==100000)note('点の合計',G,JSON.stringify(X));
   if(X.delta.some(d=>d%100))note('端数',G);
   const all=[].concat(...G.P.map(p=>p.hand.concat(p.drawn>=0?[p.drawn]:[],...p.melds.map(m=>m.ids),p.river.filter(r=>!r.c).map(r=>r.id))),G.wall.slice(G.pos,122),G.wall.slice(122+G.kans));
   if(all.length!==136||new Set(all).size!==136)note('牌の数',G,all.length+'');
   if(X.k==='win')X.wins.forEach(w=>{const p=G.P[w.p];wins.push({hand:p.hand,melds:p.melds,win:X.id,tsumo:X.tsumo,riichi:p.riichi,yaku:w.yaku.map(y=>y[0]),han:w.han,fu:w.fu,ym:w.yakuman,text:w.text,dealer:w.p===G.dealer,seat:MJ.seatWind(G,w.p),round:27+G.round,dora:X.dora,ura:X.ura,opts:G.opts})});
   if(X.k==='draw'){const tp=[0,1,2,3].filter(q=>waits(G.P[q]).length);if(tp.join()!==X.tenpai.join())note('テンパイ判定',G)}
   MJ.nextHand(G);if(G.phase!=='gameEnd'&&(G.kans||G.phase!=='draw'))note('次局',G);continue}
  // 審判チェック
  if(G.phase==='claim'&&G.last){const L=G.last,t=T(L.id);
   for(let q=0;q<4;q++)if(q!==L.from){const p=G.P[q],w=waits(p);if(w.join()!==p.waits.join())note('待ち',G,q+':'+w+'/'+p.waits);
    const river=p.river.some(r=>w.includes(T(r.id)));const f=river||miss[q]||perm[q];if(f&&w.includes(t))st.furi++;
    const sh=w.includes(t)&&!f&&!!MJ.judge(G,q,L.id,false,L.chankan);const c=MJ.claimOptions(G,q);
    if(c.ron!==sh)note('ロン可否',G,q+' '+c.ron+'/'+sh);
    const rem=122-G.pos-G.kans,n=p.hand.filter(i=>T(i)===t).length;
    if((L.chankan||p.riichi||rem===0)&&(c.pon.length||c.chi.length||c.kan))note('鳴けないはず',G);
    if(c.chi.length&&(q!==(L.from+1)%4||t>=27))note('チー相手',G);
    if(!L.chankan&&!p.riichi&&rem>0&&n>=2&&!c.pon.length&&p.hand.length>4)note('ポン漏れ',G);
    c.chi.forEach(u=>{const x=[...u.map(T),t].sort((a,b)=>a-b);if(x[1]!==x[0]+1||x[2]!==x[1]+1||((x[0]/9)|0)!==((x[2]/9)|0)||u.some(i=>!p.hand.includes(i)))note('チーの形',G)});
   }
   if(G.ask){st.asks++;const a=G.ask,op=[];if(a.ron)op.push({k:'ron'});a.pon.forEach(u=>op.push({k:'pon',use:u}));a.chi.forEach(u=>op.push({k:'chi',use:u}));if(a.kan)op.push({k:'kan'});
    let x=R()<(style<.3?.8:.3)?op[Math.floor(R()*op.length)]:{k:'pass'};if(a.ron&&R()<.6)x={k:'ron'};MJ.answer(G,x)}
   const before=G.P.map(p=>p.waits.includes(t)),ph=G.result;MJ.step(G);
   if(G.phase!=='handEnd')for(let q=0;q<4;q++)if(q!==L.from&&before[q]){miss[q]=true;if(G.P[q].riichi)perm[q]=true}
   continue}
  if(G.phase==='act'){const q=G.turn,p=G.P[q],a=MJ.acts(G);const size=p.hand.length+(p.drawn>=0?1:0)+3*p.melds.length;if(size!==14)note('手牌枚数',G,size+'');
   if(p.drawn>=0){const cc=cnt(p.hand.concat([p.drawn]));const ok=complete(cc)&&!!MJ.judge(G,q,p.drawn,true);if(ok!==a.tsumo)note('ツモ可否',G);if(complete(cc)&&p.melds.every(m=>m.k==='ankan')&&!a.tsumo)note('門前ツモ漏れ',G);
    a.riichi.forEach(i=>{const h=p.hand.concat([p.drawn]).filter(x=>x!==i);if(!waits({hand:h,melds:p.melds}).length)note('ノーテンリーチ',G)});
    const all=p.hand.concat([p.drawn]);if(!p.riichi&&p.melds.every(m=>m.k==='ankan')&&G.scores[q]>=1000&&122-G.pos-G.kans>=4&&!a.riichi.length&&all.some(i=>waits({hand:all.filter(x=>x!==i),melds:p.melds}).length))note('リーチ漏れ',G)}
   if(q===0&&MJ.needHuman(G)){const op=[];if(a.tsumo)op.push({k:'tsumo'},{k:'tsumo'},{k:'tsumo'});a.riichi.slice(0,2).forEach(i=>op.push({k:'riichi',id:i}));a.ankan.forEach(t=>op.push({k:'ankan',t}));a.kakan.forEach(i=>op.push({k:'kakan',id:i}));if(a.kyushu)op.push({k:'kyushu'});
    let x;if(op.length&&R()<.8)x=op[Math.floor(R()*op.length)];else if(style>.5){// まともに打つ
      const all=p.hand.concat(p.drawn>=0?[p.drawn]:[]);let best=99;a.discards.forEach(i=>{const c=cnt(all);c[T(i)]--;const s=MJ.shanten(c,p.melds.length)+R()*.5;if(s<best){best=s;x={k:'discard',id:i}}})}
    else x={k:'discard',id:a.discards[Math.floor(R()*a.discards.length)]};
    if(x.k==='discard'||x.k==='riichi'){miss[0]=false}
    MJ.act(G,x)}
   else{ // 覗き見検査: 見えない牌を入れ替えても同じ手を選ぶか
    const peek=q!==0&&R()<.15;let alt,s=Math.floor(R()*1e9);
    if(peek){alt=JSON.parse(JSON.stringify(G));const slots=[];for(let k=0;k<4;k++)if(k!==q)alt.P[k].hand.forEach((_,i)=>slots.push([alt.P[k].hand,i]));const ind=new Set();for(let i=0;i<=G.kans;i++)ind.add(126+2*i);for(let i=G.pos;i<136;i++)if(!(i>=122&&i<122+G.kans)&&!ind.has(i))slots.push([alt.wall,i]);
     const v=slots.map(([a,i])=>a[i]);for(let i=v.length-1;i>0;i--){const j=Math.floor(R()*(i+1));[v[i],v[j]]=[v[j],v[i]]}slots.forEach(([a,i],n)=>a[i]=v[n]);}
    const keep=Math.random;Math.random=rng(s);const ol=p.river.length,om=JSON.stringify(p.melds.length);MJ.step(G);const sig=H=>H.phase+(H.phase==='handEnd'?'':JSON.stringify([H.P[q].river,H.P[q].melds,H.P[q].riichi]));const s1=sig(G);
    if(peek){st.peek++;Math.random=rng(s);MJ.step(alt);if(sig(alt)!==s1)note('覗き見',G)}Math.random=keep;
    if(G.P[q].river.length>ol)miss[q]=false}
   continue}
  MJ.step(G)}
 st.games++}
wins.forEach(w=>w.tsumo?st.tsumo++:st.ron++);
console.log(JSON.stringify(st),'異常:',Object.keys(bad).map(k=>k+' '+bad[k].n));Object.keys(bad).forEach(k=>console.log(k,bad[k][0]));fs.writeFileSync('wins'+(process.argv[4]||'')+'.json',JSON.stringify(wins.map(w=>(w))));
