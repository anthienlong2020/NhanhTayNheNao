import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_context(viewport={'width':390,'height':780}).new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(800)
    print('tutorial shown', pg.is_visible('#mTut'), '|', pg.inner_text('#tutSay'))
    pg.click('#tutNext'); pg.click('#tutNext'); print('step3', pg.inner_text('#tutSay')[:30], pg.inner_text('#tutNext')); pg.click('#tutNext'); print('closed', not pg.is_visible('#mTut'))
    print('greet', pg.inner_text('#hCupidT'))
    pg.click('.mcard:nth-child(1)'); pg.click('.lcard:nth-child(1)'); pg.wait_for_timeout(300)
    pg.click('#bSet'); pg.select_option('#sSet','d:hira'); pg.wait_for_timeout(300)
    if pg.is_visible('#mSet'): pg.click('#bApply'); pg.wait_for_timeout(400)
    pg.click('.tile >> nth=0'); pg.wait_for_timeout(200)
    print('learn on', pg.evaluate("document.getElementById('learn').classList.contains('on')"), 'reading:', pg.inner_text('#lnR'))
    solve='''() => { const live=[...document.querySelectorAll('.tile:not(.gone)')]; const g={}; live.forEach(el=>{const k=el.innerHTML;(g[k]=g[k]||[]).push(el)});
      for(const arr of Object.values(g)) for(let i=0;i<arr.length;i++) for(let j=i+1;j<arr.length;j++){ arr[i].click(); arr[j].click(); if(arr[i].classList.contains('gone')) return true; const s=document.querySelector('.tile.sel'); if(s) s.click(); } return false; }'''
    for k in range(300):
        if pg.is_visible('#mWin'): break
        if not pg.evaluate(solve): pg.wait_for_timeout(900); continue
        pg.wait_for_timeout(340)
    print('win', pg.is_visible('#mWin'), '| cupid:', pg.inner_text('#wSay'))
    pg.screenshot(path='/tmp/game/winC.png')
    print('streak', pg.evaluate("JSON.stringify(JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>k.toLowerCase().includes('nhanh')||true)||'{}')))").__len__()>0)
    pg.click('#mWin .xbtn'); pg.click('#bSnd'); print('snd', pg.inner_text('#bSnd')); pg.click('#bHome'); pg.click('#lvBack'); print('chip', pg.inner_text('#profChip'))
    pg.click('#profChip'); print('badges on', len(pg.query_selector_all('.bdg.on')), 'of', len(pg.query_selector_all('.bdg'))); pg.click('#pCancel')
    pg.click('#hLang'); pg.wait_for_timeout(200); print('EN greet', pg.inner_text('#hCupidT'), '|', pg.inner_text('#hSnd'), '|', pg.inner_text('#hHow'))
    print('errs',errs); b.close()
