import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':780},accept_downloads=True); pg=ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: m.type=='error' and errs.append(m.text))
    pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(400)
    def apply(mode,**kw):
        pg.click('#bSet'); pg.select_option('#sMode',mode)
        for k,v in kw.items(): 
            if k=='seed': pg.fill('#sSeed',v)
            else: pg.select_option('#'+k,v)
        pg.click('#bApply'); pg.wait_for_timeout(500)
    # solver via exposed DOM: click matching pair that game accepts
    solve='''() => { const live=[...document.querySelectorAll('.tile:not(.gone)')];
      const g={}; live.forEach(el=>{(g[el.innerText||el.textContent]=g[el.innerText||el.textContent]||[]).push(el)});
      for(const arr of Object.values(g)) for(let i=0;i<arr.length;i++) for(let j=i+1;j<arr.length;j++){
        arr[i].click(); arr[j].click(); if(arr[i].classList.contains('gone')) return true;
        const s=document.querySelector('.tile.sel'); if(s) s.click(); }
      return false; }'''
    # --- quake: all 7 levels play to the end
    for lv in range(1,8):
        apply('quake',sQ=str(lv),sSize='6x4')
        n=0
        for k in range(200):
            if pg.is_visible('#mWin'): break
            if not pg.evaluate(solve): pg.wait_for_timeout(900); continue
            n+=1; pg.wait_for_timeout(340)
        print('quake lv',lv,'moves',n,'win',pg.is_visible('#mWin'), pg.inner_text('#winTxt').split('\n')[0] if pg.is_visible('#mWin') else '')
        if pg.is_visible('#mWin'): pg.click('#bView')
    pg.screenshot(path='/tmp/game/shotQ.png')
    # --- memory level 2: peek then play
    apply('memory',sM='2')
    print('banner', pg.is_visible('#banner'), 'tiles', len(pg.query_selector_all('.tile')))
    pg.screenshot(path='/tmp/game/shotM1.png')
    pg.click('#bReady'); pg.wait_for_timeout(300)
    print('down', len(pg.query_selector_all('.tile.down')))
    # reveal types via JS: use G? not exposed; read faces by temporarily removing .down
    mem='''() => { const els=[...document.querySelectorAll('.tile:not(.gone)')];
      const key=e=>e.querySelector('.face').textContent||e.querySelector('img')?.src;
      const g={}; els.forEach(e=>{const k=key(e); (g[k]=g[k]||[]).push(e)});
      const arr=Object.values(g)[0]; if(!arr) return 0; arr[0].click(); arr[1].click(); return arr.length; }'''
    # wrong guess test first
    wrong='''() => { const els=[...document.querySelectorAll('.tile.down')];
      const key=e=>e.querySelector('.face').textContent; 
      for(let i=0;i<els.length;i++) for(let j=i+1;j<els.length;j++) if(key(els[i])!==key(els[j])){ els[i].click(); els[j].click(); return true; } }'''
    pg.evaluate(wrong); pg.wait_for_timeout(1100)
    print('mistakes', pg.inner_text('#mis'))
    for k in range(40):
        if pg.is_visible('#mWin'): break
        pg.evaluate(mem); pg.wait_for_timeout(600)
    print('memory win', pg.is_visible('#mWin'), pg.inner_text('#winTxt').replace('\n',' | ') if pg.is_visible('#mWin') else '')
    if pg.is_visible('#mWin'): pg.click('#bView')
    # memory lvl 7 swap mode quick sanity
    apply('memory',sM='7'); pg.click('#bReady'); pg.wait_for_timeout(200)
    pg.evaluate(wrong); pg.wait_for_timeout(1200)
    print('lvl7 ok mistakes', pg.inner_text('#mis'), 'tiles', len(pg.query_selector_all('.tile:not(.gone)')))
    # --- time mode: same seed same board; share card
    apply('time',seed='4242')
    t1=pg.evaluate('[...document.querySelectorAll(".tile")].map(e=>e.textContent).join("")')
    apply('time',seed='4242')
    t2=pg.evaluate('[...document.querySelectorAll(".tile")].map(e=>e.textContent).join("")')
    print('same seed same board', t1==t2, len(t1))
    pg.screenshot(path='/tmp/game/shotT.png')
    n=0
    for k in range(400):
        if pg.is_visible('#mWin'): break
        if not pg.evaluate(solve): pg.wait_for_timeout(900); continue
        n+=1; pg.wait_for_timeout(15)
    print('time win', pg.is_visible('#mWin'), pg.inner_text('#winTxt').replace('\n',' | ') if pg.is_visible('#mWin') else '')
    with pg.expect_download() as d: pg.click('#bShare')
    d.value.save_as('/tmp/game/card.png'); print('card', d.value.suggested_filename)
    print('errs',errs); b.close()
