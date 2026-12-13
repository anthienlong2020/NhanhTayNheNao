import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':780})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(300)
    pg.click('#bSet'); pg.select_option('#sBub','clear'); pg.click('#bApply'); pg.wait_for_timeout(500)
    pg.query_selector_all('.tile')[0].click(); pg.wait_for_timeout(200)
    pg.screenshot(path='/tmp/game/shotC.png'); print(errs); b.close()
