import json
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
def rg(a,b,skip=()): return [chr(c) for c in range(a,b+1) if c not in skip]
sets={
 'd:greek':('notosans',rg(0x3B1,0x3C9,(0x3C2,))),
 'd:ru':('notosans',rg(0x410,0x42F)+['Ё']),
 'd:hira':('notosansjp','あ い う え お か き く け こ さ し す せ そ た ち つ て と な に ぬ ね の は ひ ふ へ ほ ま み む め も や ゆ よ ら り る れ ろ わ を ん'.split()),
 'd:kata':('notosansjp','ア イ ウ エ オ カ キ ク ケ コ サ シ ス セ ソ タ チ ツ テ ト ナ ニ ヌ ネ ノ ハ ヒ フ ヘ ホ マ ミ ム メ モ ヤ ユ ヨ ラ リ ル レ ロ ワ ヲ ン'.split()),
 'd:ko':('notosanskr','ㄱ ㄴ ㄷ ㄹ ㅁ ㅂ ㅅ ㅇ ㅈ ㅊ ㅋ ㅌ ㅍ ㅎ ㅏ ㅑ ㅓ ㅕ ㅗ ㅛ ㅜ ㅠ ㅡ ㅣ'.split()),
 'd:ar':('notosansarabic','ا ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ي'.split()),
 'd:th':('notosansthai',rg(0xE01,0xE2E)),
 'd:he':('notosanshebrew','א ב ג ד ה ו ז ח ט י כ ל מ נ ס ע פ צ ק ר ש ת'.split()),
 'd:hi':('notosansdevanagari','क ख ग घ ङ च छ ज झ ञ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह'.split()),
}
import unicodedata as ud
sid=TTFont('notosanssiddham.ttf').getBestCmap()
SID=[chr(c) for c in sorted(sid) if ud.name(chr(c),'').startswith('SIDDHAM LETTER') and 'ALTERNATE' not in ud.name(chr(c))]
sets['d:han']=('notosanssc',list('一二三四五六七八九十百千万日月火水木金土人口手足目耳心山川田石大小上下中天地爱国学门马鱼鸟花家好我你'))
sets['d:nom']=('notosanssc',list('渃媄吒碎沒坦巴尼㐌咹'))
sets['d:km']=('notosanskhmer',rg(0x1780,0x17A2))
sets['d:lo']=('notosanslao','ກ ຂ ຄ ງ ຈ ຊ ຍ ດ ຕ ຖ ທ ນ ບ ປ ຜ ຝ ພ ຟ ມ ຢ ຣ ລ ວ ສ ຫ ອ ຮ'.split())
sets['d:my']=('notosansmyanmar',rg(0x1000,0x1021))
sets['d:ta']=('notosanstamil','அ ஆ இ ஈ உ ஊ எ ஏ ஐ ஒ ஓ ஔ க ங ச ஞ ட ண த ந ப ம ய ர ல வ ழ ள ற ன'.split())
sets['d:bn']=('notosansbengali','অ আ ই ঈ উ ঊ ঋ এ ঐ ও ঔ ক খ গ ঘ ঙ চ ছ জ ঝ ঞ ট ঠ ড ঢ ণ ত থ দ ধ ন প ফ ব ভ ম য র ল শ ষ স হ'.split())
sets['d:ka']=('notosansgeorgian',rg(0x10D0,0x10F0))
sets['d:hy']=('notosansarmenian',rg(0x531,0x556))
sets['d:sid']=('notosanssiddham',SID)
cache={}
def loadfont(name,chars):
    f=TTFont(f'{name}.ttf')
    opt=subset.Options(); opt.layout_features=[]; opt.notdef_outline=True
    sb=subset.Subsetter(opt); sb.populate(text=''.join(chars)); sb.subset(f)
    if 'fvar' in f:
        lim={a.axisTag:(700 if a.axisTag=='wght' else a.defaultValue) for a in f['fvar'].axes}
        f=instancer.instantiateVariableFont(f,lim)
    return f
out={}; raw={}
for sid,(fn,chars) in sets.items():
    f=loadfont(fn,chars); gs=f.getGlyphSet(); cm=f.getBestCmap(); items=[]
    for ch in chars:
        g=cm.get(ord(ch)); assert g,(sid,ch)
        bp=BoundsPen(gs); gs[g].draw(bp); b=bp.bounds; assert b,(sid,ch)
        items.append((ch,g,b))
    # uniform scale per set
    dims=sorted(max(b[2]-b[0],b[3]-b[1]) for _,_,b in items)
    mx=dims[int(len(dims)*0.7)]
    sc0=76/mx
    res={}
    for ch,g,b in items:
        cx=(b[0]+b[2])/2; cy=(b[1]+b[3])/2
        sc=min(sc0, 88/max(b[2]-b[0],b[3]-b[1]))
        sp=SVGPathPen(gs, ntos=lambda v:('%d'%round(v)) if abs(v-round(v))<1e-9 else ('%.0f'%v))
        from fontTools.pens.transformPen import TransformPen
        tp=TransformPen(sp,(sc,0,0,-sc,50-cx*sc,50+cy*sc))
        gs[g].draw(tp)
        d=sp.getCommands()
        import re
        d=re.sub(r'(\d+\.\d+)',lambda m:str(round(float(m.group(1)))),d)
        res[ch]=d
    out[sid]=res
    print(sid,len(res),sum(len(v) for v in res.values()))
flat={}
for sid_,m in out.items():
    for ch,d in m.items():
        flat.setdefault(ch,d)
json.dump(flat,open('glyphs.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump({k:list(v.keys()) for k,v in out.items()},open('lists.json','w'),ensure_ascii=False)
import os; print(os.path.getsize('glyphs.json'))
