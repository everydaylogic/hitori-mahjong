# 1局の間、手牌・枠・点数の位置が動かないか
from playwright.sync_api import sync_playwright
JS="""()=>{const r=e=>{const x=e.getBoundingClientRect();return [Math.round(x.left),Math.round(x.top)].join()};const o={};document.querySelectorAll('#hand button:not(.hide)').forEach((b,i)=>{if(!b.classList.contains('sel'))o['手牌'+i]=r(b)});['bar','table','info','r0','r2','r1','r3'].forEach(i=>o[i+(i==='info'?'':'')]=document.getElementById(i).getBoundingClientRect().top|0);return o}"""
import sys
with sync_playwright() as p:
    b=p.chromium.launch()
    for label,u in (('新','http://localhost:8123/'),):
        for w,h in ((1080,790),(810,1060)):
            c=b.new_context(viewport={'width':w,'height':h},service_workers='block');pg=c.new_page();c.add_init_script("localStorage.setItem('hitori-mahjong.set',JSON.stringify({speed:2,vol:0,solid:true,spos:'center',turned:true,far:true}));let sd=11;Math.random=()=>{sd=(sd*16807)%2147483647;return sd/2147483647}")
            pg.goto(u);pg.click('[data-a=neu]');seen={};mv={}
            for k in range(260):
                pg.wait_for_timeout(50)
                if pg.evaluate("!document.getElementById('dlg').classList.contains('hide')"):break
                for a,v in pg.evaluate(JS).items():seen.setdefault(a,set()).add(v)
                pg.evaluate("()=>{const q=s=>document.querySelector(s);if(q('#btns [data-a=pass]'))return q('#btns [data-a=pass]').click();if(q('#p0 .plate.on')){const t=[...document.querySelectorAll('#hand button:not(.off):not(.gone):not(.hide)')];t[t.length-1].click()}}")
            m=[(a,sorted(v)) for a,v in seen.items() if len(v)>1];print(label,w,h,'動いた部分:',m or 'なし');c.close()
    b.close()
