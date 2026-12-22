import sys,time,subprocess,shutil,re,os
ROOT=os.path.abspath('../..')
PORT=8310
BOT=re.search(r'BOT="""(.*?)"""',open('bot2.py').read(),re.S).group(1)
def serve(root,mode,base):
    global PORT
    p=subprocess.Popen(['python3','cfserve.py',root,str(PORT),mode,base]);time.sleep(.8);return p
def stop(p):p.kill();p.wait()
STATE="return [document.title,!!document.getElementById('title')&&!document.getElementById('title').classList.contains('hide'),(document.getElementById('off')||{}).innerText||'']"
class Cr:
    name='Chromium'
    def __init__(s):
        from playwright.sync_api import sync_playwright
        s.p=sync_playwright().start();s.b=s.p.chromium.launch();s.c=s.b.new_context(viewport={'width':1080,'height':810});s.g=s.c.new_page();s.errs=[];s.g.on('pageerror',lambda e:s.errs.append(str(e)))
    def open(s,u):
        try:s.g.goto(u,timeout=8000);return None
        except Exception as e:return str(e).split('\n')[0][:110]
    def js(s,c):return s.g.evaluate('()=>{'+c+'}')
    def close(s):s.b.close();s.p.stop()
class Wk:
    name='WebKit'
    def __init__(s):
        from selenium import webdriver
        from selenium.webdriver.webkitgtk.options import Options
        from selenium.webdriver.webkitgtk.service import Service
        o=Options();o.binary_location='/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser';o.add_argument('--automation')
        s.d=webdriver.WebKitGTK(options=o,service=Service('/usr/bin/WebKitWebDriver'));s.d.set_page_load_timeout(10);s.errs=[]
    def open(s,u):
        try:s.d.get(u);return None
        except Exception as e:return str(e).split('\n')[0][:110]
    def js(s,c):return s.d.execute_script(c)
    def close(s):
        try:s.d.quit()
        except Exception:pass
def look(b,u,wait=1.5):
    e=b.open(u);time.sleep(wait)
    try:t=b.js(STATE)
    except Exception as x:return 'NG '+str(x).split('\n')[0][:80]
    return 'OK' if t[0]=='ひとり麻雀' and t[1] else 'NG '+str(e or t)
def run(B,root,mode,base,label,play=True):
    global PORT
    PORT+=1;sv=serve(root,mode,base);b=B();U=f'http://localhost:{PORT}{base}';r={}
    try:
        r['初回']=look(b,U,2.5);r['準備完了']='OK' if '✓' in (b.js(STATE)[2]) else 'NG'
        r['2回目']=look(b,U);r['3回目']=look(b,U);r['/index.html']=look(b,U+'index.html');r['?付き']=look(b,U+'?a=1')
        stop(sv)
        r['オフライン']=look(b,U);r['オフライン2回目']=look(b,U);r['オフライン/index.html']=look(b,U+'index.html')
        if play and r['オフライン']=='OK':
            look(b,U);b.js("localStorage.setItem('hitori-mahjong.set',JSON.stringify({speed:2,vol:0}))");look(b,U)
            b.js("{const s=setTimeout;window.setTimeout=(f,t,...a)=>s(f,(t||0)/12,...a)};document.querySelector('#title [data-a=neu]').click()")
            end='';t0=time.time();n=0;resumed=None
            while time.time()-t0<120:
                x=b.js('return ('+BOT+')()');n+=1
                if n==150:
                    look(b,U,.8);resumed=b.js("const q=document.querySelector('#title [data-a=resume]');if(!q)return false;q.click();return true")
                    b.js("{const s=setTimeout;window.setTimeout=(f,t,...a)=>s(f,(t||0)/12,...a)}")
                if x.startswith('END'):end=x;break
                time.sleep(.02)
            r['オフラインで終局まで']='OK' if end else 'NG';r['つづきから']='OK' if resumed else ('NG' if resumed is False else '-')
        # 再びオンライン
        sv=serve(root,mode,base);r['再オンライン']=look(b,U)
        if b.errs:r['エラー']=b.errs
    finally:
        b.close();stop(sv)
    bad={k:v for k,v in r.items() if v not in('OK','-')}
    print(f"{label} [{b.name}]",'全部OK（%d項目）'%len(r) if not bad else '不合格 '+str(bad),flush=True)
def upgrade(B,base,m2,label):
    global PORT
    PORT+=1;shutil.rmtree('/tmp/up',ignore_errors=True);shutil.copytree(OLD,'/tmp/up')
    sv=serve('/tmp/up','plain',base);b=B();U=f'http://localhost:{PORT}{base}'
    try:
        a=look(b,U,2.5);b.js("document.querySelector('[data-a=neu]').click()");time.sleep(.6)
        for f in('index.html','sw.js','manifest.json'):shutil.copy(ROOT+'/'+f,'/tmp/up/'+f)
        o=[look(b,U,2.5) for _ in range(3)]
        ks=None
        b.js("window.__k=null;caches.keys().then(k=>{window.__k=k})");time.sleep(.5);ks=b.js('return window.__k')
        rs=b.js("return !!document.querySelector('#title [data-a=resume]')");stop(sv);x=look(b,U)
        print(label,f'[{b.name}]',a,o,'保存名',ks,'対局の続き',rs,'更新後オフライン',x,flush=True)
    finally:b.close();sv.poll() is None and stop(sv)
# 使い方: python3 mig.py [cr|wk] [比べる前の版 (既定は HEAD)]
B={'cr':Cr,'wk':Wk}[sys.argv[1] if len(sys.argv)>1 else 'cr'];REF=sys.argv[2] if len(sys.argv)>2 else 'HEAD'
shutil.rmtree('/tmp/mj_old',ignore_errors=True);shutil.copytree(ROOT,'/tmp/mj_old',ignore=shutil.ignore_patterns('.git','tools'))
for f in('index.html','sw.js','manifest.json'):open('/tmp/mj_old/'+f,'wb').write(subprocess.check_output(['git','-C',ROOT,'show',REF+':'+f]))
OLD='/tmp/mj_old'
run(B,ROOT,'cf','/','転送あり(Cloudflare Pages相当)')
run(B,ROOT,'plain','/hitori-mahjong/','GitHub Pages相当')
upgrade(B,'/hitori-mahjong/','plain','前の版からの更新')
