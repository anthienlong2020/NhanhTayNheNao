import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':780},accept_downloads=True); pg=ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(300)
    pg.click('#bSet'); pg.set_input_files('#fImgs','/tmp/game/t.png'); pg.wait_for_timeout(600)
    with pg.expect_download() as d: pg.click('#bPackSave')
    path='/tmp/game/pack.json'; d.value.save_as(path); print('saved', d.value.suggested_filename)
    pg.click('#bClearImgs'); pg.wait_for_timeout(100)
    pg.set_input_files('#fPack',path); pg.wait_for_timeout(500)
    print('thumbs', len(pg.query_selector_all('#thumbs img')), pg.inner_text('#toast'), errs)
    pg.screenshot(path='/tmp/game/shotP.png'); b.close()
