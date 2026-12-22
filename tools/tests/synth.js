const MJ=require('../engine.js'),fs=require('fs');const R=n=>Math.floor(Math.random()*n);const out=[];
while(out.length<30000){
 const left=Array(34).fill(0).map((_,t)=>[0,1,2,3].map(i=>t*4+i));const mode=R(8);const suit=R(3);
 const okT=t=>mode===0?t>=27||((t/9)|0)===suit:mode===1?((t/9)|0)===suit:mode===2?MJ.isYao(t):mode===3?t>=27:mode===4?[19,20,21,23,25,32].includes(t):true;
 const take=(t,n)=>left[t].length<n?null:left[t].splice(0,n);
 let hand=[],melds=[],fail=false;const closedOnly=R(2);
 for(let i=0;i<4&&!fail;i++){let t=R(34),tries=0;const run=mode===2||mode===3?R(10)===0:R(10)<(mode===5?2:7);
  while(!okT(t)&&tries++<200)t=R(34);
  if(run){ if(t>=27||t%9>6){fail=true;break;} const ids=[t,t+1,t+2].map(x=>take(x,1));if(ids.some(x=>!x)){fail=true;break;}const f=[].concat(...ids);
   if(!closedOnly&&R(3)===0)melds.push({k:'chi',t,ids:f});else hand.push(...f);}
  else{const kan=R(4)===0;const ids=take(t,kan?4:3);if(!ids){fail=true;break;}
   if(kan)melds.push({k:closedOnly||R(2)?'ankan':'minkan',t,ids});else if(!closedOnly&&R(2))melds.push({k:'pon',t,ids});else hand.push(...ids);}}
 if(fail)continue;
 let t=R(34),z=0;while((!okT(t)||left[t].length<2)&&z++<300)t=R(34);const pr=take(t,2);if(!pr)continue;hand.push(...pr);
 if(R(12)===0&&!melds.length){hand=[];const s=new Set();while(s.size<7)s.add(R(34));s.forEach(t=>hand.push(t*4+R(2),t*4+2+R(2)));}
 const win=hand[R(hand.length)],tsumo=R(2)===1,closed=melds.every(m=>m.k==='ankan'),riichi=closed&&R(2)?1:0;
 const opts={kuitan:R(2)===1,red:true,kiriage:false};const round=27+R(2),seat=27+R(4);const all=hand.concat(...melds.map(m=>m.ids));
 const di=[R(136)];const dt=MJ.doraNext(di[0]>>2);
 const ev=MJ.evaluate({c:MJ.counts(hand),melds,win:win>>2,tsumo,riichi,ippatsu:false,round,seat,opts,dora:all.filter(i=>(i>>2)===dt).length,aka:all.filter(MJ.isRed).length,ura:0});
 const h=hand.slice();h.splice(h.indexOf(win),1);
 let text=null;if(ev){const u=n=>Math.ceil(n/100)*100;text=tsumo?(seat===27?[u(ev.base*2)]:[u(ev.base*2),u(ev.base)]):[u(ev.base*(seat===27?6:4))];}
 out.push({hand:h,melds,win,tsumo,riichi,pts:text,han:ev&&ev.han,fu:ev&&ev.fu,ym:ev&&ev.yakuman,yaku:ev&&ev.yaku,round,seat,di,opts});
}
fs.writeFileSync('synth.json',JSON.stringify(out));
