import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':780},accept_downloads=True); pg=ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(500); pg.wait_for_timeout(600); pg.click('#mTut .xbtn')
    print('home visible', pg.is_visible('#home'), 'cards', len(pg.query_selector_all('.mcard')), 'app hidden', not pg.is_visible('#app'))
    pg.screenshot(path='/tmp/game/shotH.png')
    solve='''() => { const live=[...document.querySelectorAll('.tile:not(.gone)')];
      const g={}; live.forEach(el=>{const k=el.textContent;(g[k]=g[k]||[]).push(el)});
      for(const arr of Object.values(g)) for(let i=0;i<arr.length;i++) for(let j=i+1;j<arr.length;j++){
        arr[i].click(); arr[j].click(); if(arr[i].classList.contains('gone')) return true;
        const s=document.querySelector('.tile.sel'); if(s) s.click(); }
      return false; }'''
    def play():
        for k in range(300):
            if pg.is_visible('#mWin'): return True
            if not pg.evaluate(solve): pg.wait_for_timeout(900); continue
            pg.wait_for_timeout(340)
        return False
    # --- quake
    pg.click('.mcard:nth-child(2)'); pg.wait_for_timeout(200)
    print('levels title', pg.inner_text('#lvTitle'), 'cards', len(pg.query_selector_all('.lcard')), 'locked', len(pg.query_selector_all('.lcard.lock')))
    pg.screenshot(path='/tmp/game/shotL1.png')
    pg.click('#lvSet'); pg.select_option('#sSize','6x4'); pg.click('#bApply'); pg.wait_for_timeout(200)
    pg.click('.lcard:nth-child(2)'); pg.wait_for_timeout(300)  # locked lv2
    print('still on levels', pg.is_visible('#lvScreen'))
    pg.click('.lcard:nth-child(1)'); pg.wait_for_timeout(500)
    print('in game', pg.is_visible('#app'), 'tiles', len(pg.query_selector_all('.tile')))
    print('win', play(), pg.inner_text('#winTxt').replace('\n',' | '))
    print('table rows', len(pg.query_selector_all('#winTable tr')), 'next btn', pg.is_visible('#bNext'))
    pg.screenshot(path='/tmp/game/shotW.png')
    pg.click('#bNext'); pg.wait_for_timeout(500); print('lv2 game', pg.is_visible('#app'), 'tiles', len(pg.query_selector_all('.tile')))
    pg.click('#bHome'); pg.wait_for_timeout(200)
    print('back to levels', pg.is_visible('#lvScreen'), 'locked now', len(pg.query_selector_all('.lcard.lock')), 'done', len(pg.query_selector_all('.lcard.done')))
    pg.click('#lvBack'); print('home', pg.is_visible('#home'), pg.inner_text('.mcard:nth-child(2) .st'))
    # --- memory
    pg.click('.mcard:nth-child(3)'); names=pg.eval_on_selector_all('.lcard b','e=>e.map(x=>x.textContent)'); print(names)
    # --- classic
    pg.click('#lvBack'); pg.click('.mcard:nth-child(1)'); print('classic cards', len(pg.query_selector_all('.lcard')))
    pg.click('.lcard:nth-child(1)'); pg.wait_for_timeout(400); print('classic win', play(), pg.inner_text('#winTxt').replace('\n',' | '))
    pg.click('#bMenu'); print('menu back', pg.is_visible('#lvScreen'))
    # --- time
    pg.click('#lvBack'); pg.click('.mcard:nth-child(4)'); pg.wait_for_timeout(200)
    pg.screenshot(path='/tmp/game/shotLT.png')
    pg.click('.tbox button.pri'); pg.wait_for_timeout(500); print('time game tiles', len(pg.query_selector_all('.tile')), 'hint hidden', not pg.is_visible('#bHint'))
    # settings from home
    pg.click('#bHome'); pg.click('#lvBack'); pg.click('#hSet'); print('settings open', pg.is_visible('#mSet'), 'size row hidden', not pg.is_visible('#rowSize')); pg.click('#bApply')
    print('errs',[e for e in errs if 'manifest' not in e]); b.close()
