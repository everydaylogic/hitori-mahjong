import json,time,re,os
from selenium import webdriver
from selenium.webdriver.webkitgtk.options import Options
from selenium.webdriver.webkitgtk.service import Service
o=Options();o.binary_location='/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser';o.add_argument('--automation')
d=webdriver.WebKitGTK(options=o,service=Service('/usr/bin/WebKitWebDriver'))
try:
    d.set_window_size(1080,850);d.get('http://localhost:8123/');time.sleep(2)
    print(d.execute_script('return navigator.userAgent'));print('size',d.execute_script('return [innerWidth,innerHeight]'));print('off:',d.execute_script("return document.getElementById('off').innerText"))
    d.execute_script("window.__e=[];addEventListener('error',e=>__e.push(e.message));localStorage.setItem('hitori-mahjong.set',JSON.stringify({speed:2,red:true,felt:'olive',spos:'center',turned:true,far:true,solid:true,vol:3}))");d.save_screenshot('w_title.png')
    d.get('http://localhost:8123/');time.sleep(1)
    d.execute_script("window.__e=[];addEventListener('error',e=>__e.push(e.message));{const s=setTimeout;window.setTimeout=(f,t,...a)=>s(f,(t||0)/10,...a)}")
    src=open('bot2.py').read();B=re.search(r'BOT="""(.*?)"""',src,re.S).group(1)
    d.execute_script("document.querySelector('[data-a=neu]').click()");ends=0;res=0;n=0;t0=time.time();big=False
    while ends<3 and time.time()-t0<300:
        r=d.execute_script('return ('+B+')()');n+=1
        if n==60:d.save_screenshot('w_mid.png')
        if not big and d.execute_script("return !!document.querySelector('#btns [data-a=pon],#btns [data-a=riichi],#btns [data-a=chi]')"):d.save_screenshot('w_btn.png');big=True
        if r=='dlg' : res+=1
        if d.execute_script("return !!document.querySelector('#dlg:not(.hide) .wh')") and res<3: d.save_screenshot('w_res.png')
        if r.startswith('END'):ends+=1;print(r.replace('\n',' '));d.execute_script("document.querySelector('#dlg [data-a=neu]').click()")
        time.sleep(.03)
    print('終局',ends,'操作',n,'エラー',d.execute_script('return __e'),d.execute_script('return __s'))
finally: d.quit()
