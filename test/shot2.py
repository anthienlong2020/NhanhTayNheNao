import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for i,(w,h) in enumerate([(390,780),(1200,700)]):
        pg=b.new_page(viewport={'width':w,'height':h})
        errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(1500)
        pg.screenshot(path=f'/tmp/game/shotL{i}.png'); print('errs',errs, pg.is_visible('#bInst'))
    pg.click('#bInst',force=True); pg.wait_for_timeout(200); print('how', pg.is_visible('#mHow'))
    b.close()
