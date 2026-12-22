const MJ=require('../engine.js');const fs=require('fs');
const N=+process.argv[2]||200, lv=(process.argv[3]||'1,1,1,1').split(',').map(Number);
const bool=()=>Math.random()<.5; const out=[];let st={hands:0,win:0,tsumo:0,draw:0,abort:{},games:0,yaku:{}},rank=[[],[],[],[]],wins=[0,0,0,0],deal=[0,0,0,0];let maxms=0;
for(let g=0;g<N;g++){
 const G=MJ.newGame({length:bool()?'east':'half',red:bool(),kuitan:bool(),tobi:bool(),doubleRon:bool(),extend:bool(),tenpaiRenchan:bool(),ippatsu:bool()});G.auto=true;G.levels=lv;
 let n=0;
 while(G.phase!=='gameEnd'){
  if(G.phase==='handEnd'){const R=G.result;st.hands++;
   const sum=G.scores.reduce((a,b)=>a+b)+G.sticks*1000; if(sum!==100000) throw Error('sum '+sum+JSON.stringify(R));
   const all=[].concat(...G.P.map(p=>p.hand.concat(p.drawn>=0?[p.drawn]:[],...p.melds.map(m=>m.ids),p.river.filter(r=>!r.c).map(r=>r.id))),G.wall.slice(G.pos,122-0),G.wall.slice(122+G.kans));
   if(new Set(all).size!==all.length||all.length!==136) throw Error('tiles '+all.length+' '+new Set(all).size+' '+JSON.stringify(R));
   if(R.k==='win'){st.win++;if(R.tsumo)st.tsumo++;R.wins.forEach(w=>{wins[w.p]++;w.yaku.forEach(y=>st.yaku[y[0]]=(st.yaku[y[0]]||0)+1);
     const p=G.P[w.p];out.push({hand:p.hand,melds:p.melds,win:R.id,tsumo:R.tsumo,riichi:p.riichi,yaku:w.yaku.map(y=>y[0]),han:w.han,fu:w.fu,ym:w.yakuman,text:w.text,dealer:w.p===G.dealer,seat:MJ.seatWind(G,w.p),round:27+G.round,dora:R.dora,ura:R.ura,opts:G.opts})});if(!R.tsumo)deal[R.from]++;}
   else if(R.k==='draw')st.draw++;else st.abort[R.name]=(st.abort[R.name]||0)+1;
   MJ.nextHand(G);continue;}
  const t=process.hrtime.bigint();MJ.step(G);const ms=Number(process.hrtime.bigint()-t)/1e6;if(ms>maxms)maxms=ms;
  if(++n>20000)throw Error('stuck');
 }
 st.games++;MJ.ranking(G).forEach((p,i)=>rank[p].push(i+1));
}
console.log(JSON.stringify(st));console.log('avg rank',rank.map(r=>(r.reduce((a,b)=>a+b)/r.length).toFixed(2)),'win%',wins.map(w=>(100*w/st.hands).toFixed(1)),'dealin%',deal.map(w=>(100*w/st.hands).toFixed(1)),'max ms',maxms.toFixed(1));
fs.writeFileSync('wins.json',JSON.stringify(out));
