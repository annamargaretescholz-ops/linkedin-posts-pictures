import json,sys,os
from playwright.sync_api import sync_playwright
G='#C2A06A'; G2='#DCC290'
gantt=f'''<svg class="gantt" viewBox="0 0 300 220"><line x1="10" y1="0" x2="10" y2="210" stroke="{G}" stroke-width="2"/><line x1="10" y1="210" x2="270" y2="210" stroke="{G}" stroke-width="2"/>
<g fill="{G}"><rect x="20" y="20" width="70" height="14" rx="7" opacity=".4"/><rect x="50" y="56" width="90" height="14" rx="7" opacity=".55"/><rect x="104" y="92" width="56" height="14" rx="7" opacity=".7"/><rect x="88" y="128" width="104" height="14" rx="7" opacity=".85"/><rect x="170" y="164" width="130" height="14" rx="7" fill="{G2}"/></g></svg>'''
def cover(title, sub, tag=""):
    return f'<div class="s cover">{gantt}<div class="txt"><h1>{title}</h1>{f"<p class=sub>{sub}</p>" if sub else ""}</div><div class="foot"><span>{tag}</span><span>@leadbeyondtheplan</span></div></div>'
def body(n, total, title, lines, note=""):
    ls=''.join(f'<p>{l}</p>' for l in lines)
    return f'<div class="s body"><div class="num">{n} / {total}</div><h2>{title}</h2><div class="rule"></div><div class="ls">{ls}</div>{f"<p class=note>{note}</p>" if note else ""}<div class="foot"><span></span><span>@leadbeyondtheplan</span></div></div>'
def quote(q, sm, tag):
    return f'<div class="s quote"><div class="frame"></div><h1>{q}</h1><p class="sm">{sm}</p><div class="foot"><span>{tag}</span><span>@leadbeyondtheplan</span></div></div>'
F='<div class="foot"><span>{t}</span><span>@leadbeyondtheplan</span></div>'
def num(n,t): return f'<div class="num" style="font-size:24px;color:#C2A06A;font-weight:500">{n} / {t}</div>'
def story(n,t,h,lines=()):
    ls=''.join(f'<p>{l}</p>' for l in lines)
    return f'<div class="s story">{num(n,t)}<h2>{h}</h2>{"<div class=rule></div><div class=ls>"+ls+"</div>" if lines else ""}{F.format(t="")}</div>'
def big(n,t,s): return f'<div class="s big">{num(n,t)}<div class="stmt">{s}</div>{F.format(t="")}</div>'
def cta(n,t,s): return f'<div class="s cta">{num(n,t)}<div class="stmt">{s}</div><div class="act"><span>Save</span><span>Share</span><span>Follow</span></div>{F.format(t="")}</div>'
Q=[("Do now","Important and urgent","Reviewing the bill of quantities. It sat on the critical path."),
   ("Schedule","Important, not urgent","The tree felling permit from the nature authority."),
   ("Delegate","Urgent, not important","Setting up file access for the planner."),
   ("Park it","Neither","Kitchen wishes. They can wait.")]
AX=["URGENT","NOT URGENT","Top row: important. Bottom row: not important."]
def matrix(on=None, full=True):
    cells=''
    for i,(a,b,c) in enumerate(Q):
        cls=' class="on"' if on==i else ''
        cells+=f'<div{cls}><b>{a}</b><span>{b}</span>{"<span>"+c+"</span>" if full else ""}</div>'
    return f'<div class="mx">{cells}<span class="ax" style="left:0;top:-44px">{AX[0]}</span><span class="ax" style="left:50%;top:-44px;padding-left:4px">{AX[1]}</span><span class="ax" style="left:0;bottom:-44px">{AX[2]}</span></div>'
def mx_slide(n,t,h,sub=None):
    return f'<div class="s body">{num(n,t)}<h2 style="font-size:72px;margin-top:40px">{h}</h2>{matrix()}{F.format(t="")}</div>'
def quad(n,t,i):
    a,b,c=Q[i]; mini=''.join(f'<i class="on"></i>' if j==i else '<i></i>' for j in range(4))
    return f'<div class="s story"><div class="mini">{mini}</div>{num(n,t)}<h2>{a}</h2><div class="rule"></div><div class="ls"><p style="color:#C2A06A">{b}.</p><p>{c}</p></div>{F.format(t="")}</div>'
def vs(n,t,h,l,r):
    lc=''.join(f'<p>{x}</p>' for x in l[1]); rc=''.join(f'<p>{x}</p>' for x in r[1])
    return f'<div class="s story">{num(n,t)}<h2 style="margin-top:120px">{h}</h2><div class="vs2"><div><h3>{l[0]}</h3>{lc}</div><div><h3>{r[0]}</h3>{rc}</div></div>{F.format(t="")}</div>'
def steps(n,t,h,items,on=None):
    rows=''.join(f'<div{" class=on" if on==k else ""}><b>{a}</b><p><strong>{b}</strong><span>{c}</span></p></div>' for k,(a,b,c) in enumerate(items))
    return f'<div class="s body">{num(n,t)}<h2 style="font-size:72px;margin-top:60px">{h}</h2><div class="st">{rows}</div>{F.format(t="")}</div>'
# Usage: python3 render.py posts.json outdir
# posts.json: {"<post name>": [ {"t":"cover","title":..,"sub":..,"tag":..}, {"t":"story","h":..,"lines":[..]},
#   {"t":"big","s":..}, {"t":"cta","s":..}, {"t":"quote","q":..,"sm":..,"tag":..}, {"t":"matrix","h":..},
#   {"t":"quad","i":0..3}, {"t":"steps","h":..,"items":[[letter,name,question],..],"on":index or null}, {"t":"vs","h":..,"l":[title,[lines]],"r":[title,[lines]]} ] }
# matrix/quad accept "q":[[name,sub,example]x4] (order TL,TR,BL,BR) and matrix "ax":[left col,right col,bottom note].
# Use <i>..</i> for gold italic accent words.
def build(slides):
    n=len(slides); out=[]
    for k,s in enumerate(slides,1):
        t=s["t"]
        if t=="cover": out.append(cover(s["title"],s.get("sub",""),s.get("tag","")))
        elif t=="story": out.append(story(k,n,s["h"],s.get("lines",[])))
        elif t=="big": out.append(big(k,n,s["s"]))
        elif t=="cta": out.append(cta(k,n,s["s"]))
        elif t=="quote": out.append(quote(s["q"],s.get("sm",""),s.get("tag","")))
        elif t=="matrix":
            global Q, AX
            if "q" in s: Q=[tuple(x) for x in s["q"]]
            if "ax" in s: AX=s["ax"]
            out.append(mx_slide(k,n,s["h"]))
        elif t=="quad":
            if "q" in s: Q=[tuple(x) for x in s["q"]]
            out.append(quad(k,n,s["i"]))
        elif t=="steps": out.append(steps(k,n,s["h"],s["items"],s.get("on")))
        elif t=="vs": out.append(vs(k,n,s["h"],s["l"],s["r"]))
    return out
if __name__=="__main__":
    from playwright.sync_api import sync_playwright
    here=os.path.dirname(os.path.abspath(__file__))
    posts=json.load(open(sys.argv[1])); outdir=sys.argv[2]; os.makedirs(outdir,exist_ok=True)
    css=open(os.path.join(here,'style.css')).read()
    html='<html><head><meta charset=utf-8><style>'+css+'</style></head><body>'; idx=[]
    for name,slides in posts.items():
        for i,s in enumerate(build(slides),1): html+=s; idx.append(f"{name}-{i}")
    page=os.path.join(here,'_render.html'); open(page,'w').write(html+'</body></html>')
    with sync_playwright() as p:
        exe='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
        b=p.chromium.launch(executable_path=exe,args=['--no-sandbox'])
        pg=b.new_page(viewport={'width':1080,'height':1350}); pg.goto('file://'+page); pg.wait_for_timeout(700)
        for e,nm in zip(pg.query_selector_all('.s'),idx): e.screenshot(path=os.path.join(outdir,nm+'.png'))
        b.close()
    print(len(idx),'slides')
