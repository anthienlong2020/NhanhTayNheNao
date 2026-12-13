import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_context(viewport={'width':390,'height':780}).new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(400)
    pg.click('.mcard:nth-child(1)'); pg.click('.lcard:nth-child(3)'); pg.wait_for_timeout(300)
    pg.click('#bSet'); print([o for o in pg.eval_on_selector_all('#sSet option','e=>e.map(x=>x.textContent)')])
    pg.select_option('#sSet','d:abc'); pg.wait_for_timeout(600)
    print('modal open?', pg.is_visible('#mSet'))
    if pg.is_visible('#mSet'): pg.click('#bApply'); pg.wait_for_timeout(400)
    pg.screenshot(path='/tmp/game/abc.png')
    print('tiles text', pg.eval_on_selector_all('.tile .em','e=>e.slice(0,12).map(x=>x.textContent).join("")'), errs); b.close()
