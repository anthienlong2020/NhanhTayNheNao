import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':780},accept_downloads=True); pg=ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(400); pg.wait_for_timeout(600); pg.click('#mTut .xbtn')
    print('chip text', pg.inner_text('#profChip'))
    pg.click('#profChip'); pg.fill('#pName','LongOK'); pg.click('#pGrid button:nth-child(3)'); pg.click('#pSave'); pg.wait_for_timeout(200)
    print('chip after', pg.inner_text('#profChip'), '| home memory:', pg.inner_text('.mcard:nth-child(3) .st'))
    pg.click('.mcard:nth-child(3)'); pg.wait_for_timeout(200)
    print('cards', len(pg.query_selector_all('.lcard')), 'locked', len(pg.query_selector_all('.lcard.lock')))
    pg.screenshot(path='/tmp/game/trL.png', full_page=False)
    pg.click('.lcard:nth-child(1)'); pg.wait_for_timeout(400)
    print('tiles', len(pg.query_selector_all('.tile')), 'banner', pg.is_visible('#banner'))
    pg.click('#bReady'); pg.wait_for_timeout(300)
    mem='''() => { const els=[...document.querySelectorAll('.tile:not(.gone)')];
      const key=e=>e.querySelector('.face').textContent||e.querySelector('img')?.src;
      const g={}; els.forEach(e=>{const k=key(e); (g[k]=g[k]||[]).push(e)});
      const arr=Object.values(g)[0]; if(!arr) return 0; arr[0].click(); arr[1].click(); return arr.length; }'''
    for k in range(20):
        if pg.is_visible('#mWin'): break
        pg.evaluate(mem); pg.wait_for_timeout(700)
    print('win', pg.inner_text('#winTxt').replace('\n',' | '), '| next', pg.is_visible('#bNext'), pg.inner_text('#bNext'))
    with pg.expect_download() as d: pg.click('#bShare')
    d.value.save_as('/tmp/game/card.png'); print('card saved')
    pg.click('#bNext'); pg.wait_for_timeout(400); print('lesson2 tiles', len(pg.query_selector_all('.tile')))
    pg.click('#bHome'); print('locked now', len(pg.query_selector_all('.lcard.lock')), 'done', len(pg.query_selector_all('.lcard.done')))
    pg.click('#hLang') if False else None
    pg.screenshot(path="/tmp/game/trEn.png")
    print('errs',errs); b.close()
