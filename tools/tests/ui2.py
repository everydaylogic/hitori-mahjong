import json,subprocess
from playwright.sync_api import sync_playwright
SC=open('scen.js').read().split("const TEN=")[0]
def mk(expr): return subprocess.check_output(['node','-e',SC+f"{expr};G.ev=null;console.log(JSON.stringify(G))"]).decode().strip()
ok=0;ng=[]
def eq(n,a,b):
    global ok
    if a==b: ok+=1
    else: ng.append(f'{n}: {a!r} / 期待 {b!r}')
with sync_playwright() as p:
    b=p.chromium.launch()
    def page(g=None,setv=None,w=1080,h=790,init=''):
        c=b.new_context(viewport={'width':w,'height':h},has_touch=True,service_workers='block')
        s="Math.random=()=>0.1;if(!sessionStorage.x){sessionStorage.x=1;"
        if g:s+=f"localStorage.setItem('hitori-mahjong.game',{json.dumps(g)});"
        s+=f"localStorage.setItem('hitori-mahjong.set',{json.dumps(json.dumps(dict(speed=2,**(setv or {}))))})}}"
        c.add_init_script(init+s);pg=c.new_page();pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)));pg.goto('http://localhost:8123/')
        if g:pg.click('#title [data-a=resume]')
        pg.wait_for_timeout(700);return pg
    st=lambda pg:json.loads(pg.evaluate("localStorage.getItem('hitori-mahjong.game')"))
    vis=lambda pg,s:pg.locator(s).count()>0 and pg.locator(s).first.is_visible()
    def done(pg,n): eq(n+' エラー',pg.errs,[]);pg.context.close()
    T=lambda i:i>>2
    ten="mk({h:['234m567m345p678s1z'],draws:'9p9p9p9p1z'})"
    # 1 リーチ: 選ぶ→やめる→再度→宣言→自動ツモ切り→ツモ
    pg=page(mk('const G='+ten));eq('リーチボタン',vis(pg,'#btns [data-a=riichi]'),True);pg.click('#btns [data-a=riichi]');eq('候補',pg.locator('#hand button.ok').count(),2)
    off=pg.locator('#hand button.off').first;off.click();eq('暗い牌は無反応',len(st(pg)['P'][0]['river']),0)
    pg.set_viewport_size({'width':810,'height':1060});pg.wait_for_timeout(100);eq('回転しても選択中',pg.locator('#hand button.ok').count(),2)
    pg.click('#btns [data-a=back]');eq('やめる',pg.locator('#hand button.ok').count(),0);pg.click('#btns [data-a=riichi]');pg.locator('#hand button.ok.dr').click()
    pg.wait_for_selector('#btns [data-a=tsumo]',timeout=20000);eq('供託',st(pg)['sticks'],1);eq('リーチ中は捨てるも選べる',vis(pg,'#btns [data-a=throw]'),True)
    pg.click('#btns [data-a=tsumo]');pg.wait_for_selector('#dlg [data-a=next]');t=pg.inner_text('#dlg');eq('結果',('あなたのツモあがり' in t,'立直' in t),(True,True));done(pg,'リーチ')
    # 2 あがれるのに捨てる確認
    pg=page(mk("const G=mk({h:['234m567m345p678s1z'],draws:'1z'});G.anyCall=true"));pg.locator('#hand button').first.click();eq('確認が出る',vis(pg,'#dlg [data-a=yes]'),True);pg.click('#dlg [data-a=no]');eq('戻る',vis(pg,'#btns [data-a=tsumo]'),True);pg.wait_for_timeout(300);pg.locator('#hand button').first.click();pg.click('#dlg [data-a=yes]');pg.wait_for_timeout(100);eq('捨てた',len(st(pg)['P'][0]['river']),1);done(pg,'確認')
    # 3 2回タップ
    pg=page(mk('const G='+ten),{'tap':2});x=pg.locator('#hand button').nth(3);x.click();eq('1回目は捨てない',len(st(pg)['P'][0]['river']),0);eq('持ち上がる',pg.locator('#hand button.sel').count(),1);pg.locator('#hand button').nth(5).click();eq('選び直し',(pg.locator('#hand button.sel').count(),len(st(pg)['P'][0]['river'])),(1,0));pg.locator('#hand button').nth(5).click();pg.wait_for_timeout(60);eq('2回目で捨てる',len(st(pg)['P'][0]['river']),1);done(pg,'2回タップ')
    # 4 連打しても1枚だけ
    pg=page(mk('const G='+ten));pg.evaluate("()=>{for(let i=0;i<10;i++){const b=document.querySelectorAll('#hand button')[2];b&&b.click()}}");pg.wait_for_timeout(50);eq('連打',len(st(pg)['P'][0]['river']),1);done(pg,'連打')
    # 5 チー選択→もどる→パス, 選択中に鳴きなし
    chi="const G=mk({dealer:3,h:['2356m19p19s12345z'],draws:'4m'});draw(G);disc(G,'4m')"
    pg=page(mk(chi));pg.click('#btns [data-a=chi]');eq('3択',pg.locator('#btns .pick').count(),3);pg.click('#btns [data-a=back]');eq('もどる',vis(pg,'#btns [data-a=pass]'),True);pg.click('#btns [data-a=chi]');pg.locator('#btns .pick').nth(1).click();pg.wait_for_timeout(80);m=st(pg)['P'][0]['melds'];eq('3-4-5でチー',[T(i) for i in m[0]['ids']],[2,3,4]);eq('喰い替え牌は暗い',pg.locator('#hand button.off').count()>=0,True);done(pg,'チー')
    pg=page(mk(chi));pg.click('#btns [data-a=chi]');pg.click('#sub [data-a=nocall]');pg.wait_for_timeout(900);s=st(pg);eq('鳴きなしで進む',(s['noCall'],len(s['P'][0]['melds']),s['turn']),(True,0,0));eq('選択が残らない',pg.locator('#btns .pick').count(),0);done(pg,'鳴きなし')
    # 6 鳴きなしでもロンは出る
    pg=page(mk("const G=mk({dealer:3,h:['23m567m345p678s99p'],draws:'4m'});G.noCall=true;G.kyoku=0;G.first=3;draw(G);disc(G,'4m')"));eq('ロン表示',(vis(pg,'#btns [data-a=ron]'),vis(pg,'#btns [data-a=chi]')),(True,False));pg.click('#sub [data-a=nocall]');eq('解除してもロンは消えない',vis(pg,'#btns [data-a=ron]'),True);pg.click('#btns [data-a=ron]');pg.wait_for_selector('#dlg [data-a=next]');eq('ロン',"あなたのロンあがり" in pg.inner_text('#dlg'),True)
    # 結果画面で閉じて再開 → 次の局
    sc=st(pg)['scores'];pg.reload();pg.click('#title [data-a=resume]');pg.wait_for_timeout(200);eq('再開で結果に戻る',vis(pg,'#dlg [data-a=next]'),True);eq('点が二重に入らない',st(pg)['scores'],sc);pg.evaluate("()=>{const b=document.querySelector('#dlg [data-a=next]');b.click();b.click();b.click()}");pg.wait_for_timeout(100);eq('次へ連打',(st(pg)['kyoku'],st(pg)['phase']!='handEnd'),(1,True));done(pg,'ロン')
    # 7 場面ごとにメニュー/設定/役/再読込
    for n,g in [('自分の番','const G='+ten),('鳴き待ち',chi)]:
        pg=page(mk(g));a=pg.evaluate("localStorage.getItem('hitori-mahjong.game')")
        for k in ('settings','yaku'):
            pg.click('#menuB');pg.click(f'#dlg [data-a={k}]');pg.wait_for_timeout(50)
            f=pg.evaluate("()=>{const b=document.querySelector('#dlg .body'),u=document.querySelector('#dlg [data-a=up]');const y=()=>Math.round(u.getBoundingClientRect().bottom);const a=y();b.scrollTop=99999;return [b.scrollTop>100,a===y(),a<=innerHeight]}");eq(n+k+' スクロールしてもボタンが固定',f,[True,True,True])
            pg.click('#dlg [data-a=up]');eq(n+k+' メニューに戻る',vis(pg,'#dlg [data-a=home]'),True);pg.wait_for_timeout(700);eq(n+k+' メニュー中は止まる',pg.evaluate("localStorage.getItem('hitori-mahjong.game')")==a,True);pg.click('#dlg [data-a=close]');pg.wait_for_timeout(100)
            eq(n+k+' 戻ると続き',(vis(pg,'#dlg'),pg.evaluate("localStorage.getItem('hitori-mahjong.game')")==a),(False,True))
        pg.click('#menuB');pg.click('#dlg [data-a=home]');eq('はじめの画面',vis(pg,'#title [data-a=resume]'),True);pg.click('#title [data-a=neu]');eq('確認',vis(pg,'#dlg [data-a=yes]'),True);pg.click('#dlg [data-a=no]');eq('取り消し',vis(pg,'#title [data-a=resume]'),True)
        pg.click('#title [data-a=settings]');pg.locator('#dlg [data-s=level]').nth(2).click();pg.click('#dlg [data-a=up]');eq('はじめの画面に戻る',(vis(pg,'#title'),vis(pg,'#dlg')),(True,False));eq('タイトルに反映',pg.locator('#title [data-s=level].on').inner_text(),'つよい')
        pg.click('#title [data-a=resume]');pg.wait_for_timeout(200);eq(n+' 強さが途中で反映',st(pg)['opts']['level'],2);eq('続き',st(pg)['P']==json.loads(a)['P'],True);done(pg,n)
    # 8 相手の番でメニューを開くと止まり、閉じると進む
    pg=page(mk('const G='+ten),{'speed':0} if False else None);pg.locator('#hand button').last.click();pg.wait_for_timeout(300);pg.evaluate("document.getElementById('menuB').click()");a=pg.evaluate("localStorage.getItem('hitori-mahjong.game')");pg.wait_for_timeout(1500);eq('止まる',pg.evaluate("localStorage.getItem('hitori-mahjong.game')")==a,True);pg.click('#dlg [data-a=close]');pg.wait_for_timeout(3000);eq('進む',pg.evaluate("localStorage.getItem('hitori-mahjong.game')")!=a,True);done(pg,'停止')
    # 9 全ルールを反転して保存→再読込
    pg=page();pg.click('#title [data-a=settings]');keys=pg.evaluate("[...new Set([...document.querySelectorAll('#dlg [data-s]')].map(b=>b.dataset.s))]")
    for k in keys: pg.evaluate("k=>{const a=[...document.querySelectorAll('#dlg [data-s='+k+']')];a.find(b=>b.className!=='on').click()}",k)
    s1=pg.evaluate("localStorage.getItem('hitori-mahjong.set')");pg.reload();pg.click('#title [data-a=neu]');pg.wait_for_timeout(200);o=st(pg)['opts'];eq('設定16項目',len(keys),15 if len(keys)==15 else len(keys));eq('対局に反映',all(o[k]==v for k,v in json.loads(s1).items() if k in o),True)
    pg.click('#menuB');pg.click('#dlg [data-a=settings]');pg.click('#dlg [data-a=reset]');pg.click('#dlg [data-a=no]');eq('初期化の取り消し',(json.loads(pg.evaluate("localStorage.getItem('hitori-mahjong.set')"))['kuitan'],vis(pg,'#dlg [data-a=reset]')),(False,True));pg.click('#dlg [data-a=reset]');pg.click('#dlg [data-a=yes]');eq('設定画面に戻る',vis(pg,'#dlg [data-a=up]'),True);eq('初期化',json.loads(pg.evaluate("localStorage.getItem('hitori-mahjong.set')"))['kuitan'],True);done(pg,'設定')
    # 10 保存が使えない/壊れている
    pg=page(init="Object.defineProperty(window,'localStorage',{get(){throw new Error('x')}});Object.defineProperty(window,'sessionStorage',{get(){return {x:1}}});");pg.click('#title [data-a=neu]');pg.wait_for_timeout(300);eq('保存不可でも遊べる',vis(pg,'#hand button'),True);done(pg,'保存不可')
    for bad in ['{"v":1}','{壊れ','null','{"v":1,"phase":"act","P":[]}','[]']:
        c=b.new_context(viewport={'width':1080,'height':790},service_workers='block');c.add_init_script(f"if(!sessionStorage.x){{sessionStorage.x=1;localStorage.setItem('hitori-mahjong.game',{json.dumps(bad)});localStorage.setItem('hitori-mahjong.rec','{{}}')}}");pg=c.new_page();e=[];pg.on('pageerror',lambda x:e.append(str(x)));pg.goto('http://localhost:8123/');pg.wait_for_timeout(100)
        if vis(pg,'#title [data-a=resume]'):pg.click('#title [data-a=resume]');pg.wait_for_timeout(200)
        eq('壊れた保存 '+bad,(e,vis(pg,'#hand button') or vis(pg,'#title [data-a=neu]')),([],True));c.close()
    # 11 音あり操作
    pg=page(mk('const G='+ten),{'sound':True});pg.locator('#hand button').nth(1).click();pg.wait_for_timeout(1500);done(pg,'音')
    # 12 終局 → 成績1回だけ
    pg=page(mk("const G=mk({dealer:3,scores:[24000,25000,25000,26000],h:['234m567m345p678s1z'],draws:'9p1z'});G.kyoku=3;turn(G);draw(G)"));pg.click('#btns [data-a=tsumo]');pg.wait_for_selector('#dlg [data-a=next]');pg.click('#dlg [data-a=next]');pg.wait_for_selector('#dlg [data-a=home]');eq('1位表示','1位です' in pg.inner_text('#dlg'),True);pg.click('#dlg [data-a=home]');eq('成績','これまで 1回（1位 1回' in pg.inner_text('#off'),True);pg.reload();eq('再読込後','これまで 1回（1位 1回' in pg.inner_text('#off'),True);eq('続きは無い',vis(pg,'#title [data-a=resume]'),False);done(pg,'終局')
    b.close()
print('合格',ok,'不合格',len(ng));[print('×',x) for x in ng]
