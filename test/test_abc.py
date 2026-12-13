import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_context(viewport={'width':390,'height':780}).new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(400); pg.wait_for_timeout(600); pg.click('#mTut .xbtn')
    pg.click('.mcard:nth-child(1)'); pg.click('.lcard:nth-child(2)'); pg.wait_for_timeout(300)
    pg.click('#bSet'); print(pg.eval_on_selector_all('#sSet option','e=>e.map(x=>x.textContent)'))
    for k,v in [('han','d:han'),('nom','d:nom'),('km','d:km'),('sid','d:sid'),('my','d:my'),('ta','d:ta')]:
        pg.click('#bSet') if not pg.is_visible('#mSet') else None
        pg.select_option('#sSet',v); pg.wait_for_timeout(400)
        if pg.is_visible('#mSet'): pg.click('#bApply'); pg.wait_for_timeout(400)
        pg.screenshot(path=f'/tmp/game/abc_{k}.png')
    pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(300); pg.set_viewport_size({'width':900,'height':700}); pg.screenshot(path='/tmp/game/wide.png'); print(errs); b.close()
