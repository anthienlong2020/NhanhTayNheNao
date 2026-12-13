import sys
from playwright.sync_api import sync_playwright
url='file://'+sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':780},device_scale_factor=2,has_touch=True)
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: m.type=='error' and errs.append(m.text))
    pg.goto(url); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/game/shot1.png')
    js='''() => { const live=[...document.querySelectorAll('.tile:not(.gone)')];
      const g={}; live.forEach(el=>{(g[el.textContent]=g[el.textContent]||[]).push(el)});
      for(const arr of Object.values(g)) for(let i=0;i<arr.length;i++) for(let j=i+1;j<arr.length;j++){
        arr[i].click(); arr[j].click(); if(arr[i].classList.contains('gone')) return true;
        const s=document.querySelector('.tile.sel'); if(s) s.click(); }
      return false; }'''
    n=0
    for k in range(120):
        if not pg.evaluate(js):
            if pg.is_visible('#mWin'): break
            pg.wait_for_timeout(900); continue
        n+=1; pg.wait_for_timeout(30)
        if n==10: pg.wait_for_timeout(400); pg.screenshot(path='/tmp/game/shot2.png')
    pg.wait_for_timeout(1000)
    print('moves',n,'left',pg.inner_text('#left'),'win',pg.is_visible('#mWin'),'errs',errs)
    pg.screenshot(path='/tmp/game/shot3.png')
    pg.click('#bSet'); pg.select_option('#sShape','heart'); pg.select_option('#sSize','12x10'); pg.click('#bApply'); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/game/shot4.png')
    b.close()
