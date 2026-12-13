import sys,re
from playwright.sync_api import sync_playwright
VN=re.compile('[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]',re.I)
def scan(pg,tag):
    bad=pg.evaluate('''()=>{const o=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
      while(n=w.nextNode()){const p=n.parentElement; if(!p||p.closest('script,style'))continue; const r=p.getBoundingClientRect(); const t=n.data.trim(); if(t) o.push(t);}
      document.querySelectorAll('[title],[aria-label],[placeholder],[label]').forEach(e=>['title','aria-label','placeholder','label'].forEach(a=>{if(e.hasAttribute(a))o.push(e.getAttribute(a))}));return o}''')
    b=[x for x in bad if VN.search(x) and x not in ('🌐 Tiếng Việt','Language / Ngôn ngữ')]
    print(tag,'VN left:',b[:12])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_context(viewport={'width':390,'height':780}).new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+sys.argv[1]); pg.wait_for_timeout(400); pg.wait_for_timeout(600); pg.click('#mTut .xbtn')
    pg.click('#hLang'); pg.wait_for_timeout(200); scan(pg,'home'); pg.screenshot(path='/tmp/game/enH.png')
    pg.click('#hSet'); scan(pg,'settings'); pg.click('#bClose')
    for i,m in enumerate([1,2,3,4]):
        pg.click(f'.mcard:nth-child({m})'); pg.wait_for_timeout(150); scan(pg,'lv%d'%m)
        if m==2: pg.screenshot(path='/tmp/game/enL.png')
        pg.click('#lvBack')
    pg.click('.mcard:nth-child(3)'); pg.click('.lcard:nth-child(1)'); pg.wait_for_timeout(500); scan(pg,'memgame'); pg.screenshot(path='/tmp/game/enG.png')
    pg.click('#bLang'); pg.wait_for_timeout(200); print('back vi:', pg.inner_text('#bNew'), '|', pg.inner_text('#banMsg') if pg.is_visible('#banMsg') else '')
    pg.click('#bHome'); pg.click('#lvBack'); print('vi home:', pg.inner_text('.sub'), '|', pg.inner_text('#hLang'))
    pg.click('#hLang'); print('persist', pg.evaluate("localStorage.getItem('ntlm_lang')"), 'errs',[e for e in errs]); b.close()
