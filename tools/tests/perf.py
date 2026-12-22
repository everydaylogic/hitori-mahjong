# 遅い機械を想定(CPU 6倍遅く)して、1手ごとの処理時間を測る
import json,sys,time,re
from playwright.sync_api import sync_playwright
url=sys.argv[1];lvl=int(sys.argv[2]) if len(sys.argv)>2 else 1
BOT=re.search(r'BOT="""(.*?)"""',open('bot2.py').read(),re.S).group(1)
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1080,'height':790},device_scale_factor=2,service_workers='block');pg=c.new_page()
    c.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hitori-mahjong.set',JSON.stringify({speed:2,vol:0,solid:true,spos:'center',turned:true,far:true,level:%d}))}let sd=7;Math.random=()=>{sd=(sd*16807)%%2147483647;return sd/2147483647};window.__L=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>__L.push(e.duration))).observe({type:'longtask',buffered:true})"%lvl)
    pg.goto(url);s=c.new_cdp_session(pg);s.send('Emulation.setCPUThrottlingRate',{'rate':6});s.send('Performance.enable')
    m=lambda:{x['name']:x['value'] for x in s.send('Performance.getMetrics')['metrics']}
    pg.click('[data-a=neu]');a=m();n=0;taps=[];t0=time.time()
    while n<45 and time.time()-t0<150:
        pg.wait_for_timeout(60)
        r=pg.evaluate('()=>{const t=performance.now();const r=('+BOT+')();if(r==="d"){document.body.offsetHeight;(window.__T=window.__T||[]).push(performance.now()-t)}return r}')
        if r=='d':n+=1
        if r.startswith('END'):break
    z=m();T=sorted(pg.evaluate('window.__T'));L=sorted(pg.evaluate('window.__L'))
    q=lambda a,f:round(a[int(len(a)*f)]) if a else 0
    print(url,'打牌',n,'処理 中央%dms 最大%dms'%(q(T,.5),round(T[-1])),'| 固まり(50ms超) %d回 合計%dms 最大%dms'%(len(L),sum(L),max(L or [0])),'| 1手あたり 計算%dms レイアウト%dms スタイル%dms 全体%dms'%tuple(1000*(z[k]-a[k])/max(n,1) for k in('ScriptDuration','LayoutDuration','RecalcStyleDuration','TaskDuration')),'ノード',int(z['Nodes']))
    b.close()
