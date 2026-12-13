import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_context(viewport={'width':390,'height':780}).new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(300); pg.wait_for_timeout(600); pg.click('#mTut .xbtn')
    pg.click('#hSet'); pg.click('#mSet .xbtn'); print('settings closed', not pg.is_visible('#mSet'))
    pg.click('#profChip'); pg.keyboard.press('Escape'); print('prof esc closed', not pg.is_visible('#mProf'))
    pg.click('.mcard:nth-child(1)'); pg.click('.lcard:nth-child(1)'); pg.wait_for_timeout(400)
    solve='''() => { const live=[...document.querySelectorAll('.tile:not(.gone)')]; const g={}; live.forEach(el=>{const k=el.textContent;(g[k]=g[k]||[]).push(el)});
      for(const arr of Object.values(g)) for(let i=0;i<arr.length;i++) for(let j=i+1;j<arr.length;j++){ arr[i].click(); arr[j].click(); if(arr[i].classList.contains('gone')) return true; const s=document.querySelector('.tile.sel'); if(s) s.click(); } return false; }'''
    for k in range(200):
        if pg.is_visible('#mWin'): break
        if not pg.evaluate(solve): pg.wait_for_timeout(900); continue
        pg.wait_for_timeout(340)
    print('win shown', pg.is_visible('#mWin')); pg.screenshot(path='/tmp/game/xwin.png')
    pg.click('#mWin .xbtn'); print('win closed', not pg.is_visible('#mWin'), 'new btn visible', pg.is_visible('#bNew'))
    print(errs); b.close()
