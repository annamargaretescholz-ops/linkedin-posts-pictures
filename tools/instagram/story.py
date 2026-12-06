# Instagram Story renderer (1080x1920, black and gold).
# Usage: python3 story.py stories.json outdir
# stories.json: {"<name>": {"tag": "...", "h": "headline with <i>gold</i>", "body": ["line", ...],
#                           "sticker": "poll" | "question" | null, "foot": "optional small line"}}
# "sticker" leaves a framed empty area in the lower middle where Anna places the Instagram poll or
# question sticker by hand (stickers cannot be added through Buffer, those stories use notification publishing).
# Safe zones: nothing important in the top 250 px and bottom 300 px.
import json, os, sys
from playwright.sync_api import sync_playwright
G = '#C2A06A'; G2 = '#DCC290'
gantt = f'''<svg viewBox="0 0 300 220" style="width:300px"><line x1="10" y1="0" x2="10" y2="210" stroke="{G}" stroke-width="2"/><line x1="10" y1="210" x2="270" y2="210" stroke="{G}" stroke-width="2"/>
<g fill="{G}"><rect x="20" y="20" width="70" height="14" rx="7" opacity=".4"/><rect x="50" y="56" width="90" height="14" rx="7" opacity=".55"/><rect x="104" y="92" width="56" height="14" rx="7" opacity=".7"/><rect x="88" y="128" width="104" height="14" rx="7" opacity=".85"/><rect x="170" y="164" width="130" height="14" rx="7" fill="{G2}"/></g></svg>'''
CSS = '''
.st{width:1080px;height:1920px;background:#0A0A0A;color:#F4EFE6;position:relative;box-sizing:border-box;font-family:MR;font-weight:300;overflow:hidden}
.st .g{position:absolute;right:100px;top:300px;opacity:.9}
.st .tag{position:absolute;left:100px;top:320px;font-size:28px;letter-spacing:.18em;text-transform:uppercase;color:#C2A06A;font-weight:500}
.st .txt{position:absolute;left:100px;right:100px;top:640px}
.st h1{font-family:CG;font-weight:400;font-size:112px;line-height:1.04;margin:0;letter-spacing:-.01em}
.st i{color:#DCC290}
.st .rule{width:120px;height:2px;background:#C2A06A;margin:56px 0}
.st p{font-size:42px;line-height:1.45;margin:0 0 22px;color:#E4DDD0}
.st .stk{position:absolute;left:150px;right:150px;bottom:420px;height:330px;border:1.5px dashed rgba(194,160,106,.55);border-radius:28px}
.st .foot{position:absolute;left:100px;right:100px;bottom:300px;font-size:26px;color:#A9A296;display:flex;justify-content:space-between;border-top:1px solid #2A2724;padding-top:26px}
'''
def card(s):
    body = ''.join(f'<p>{l}</p>' for l in s.get('body', []))
    stk = '<div class="stk"></div>' if s.get('sticker') else ''
    rule = '<div class="rule"></div>' if body else ''
    return (f'<div class="st"><div class="g">{gantt}</div><div class="tag">{s.get("tag","")}</div>'
            f'<div class="txt"><h1>{s["h"]}</h1>{rule}{body}</div>{stk}'
            f'<div class="foot"><span>{s.get("foot","")}</span><span>@leadbeyondtheplan</span></div></div>')
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    fonts = open(os.path.join(here, 'style.css')).read().split('body{')[0]
    html = '<html><head><meta charset=utf-8><style>' + fonts + 'body{margin:0}' + CSS + '</style></head><body>'
    names = list(data)
    for n in names: html += card(data[n])
    page = os.path.join(here, '_story.html'); open(page, 'w').write(html + '</body></html>')
    with sync_playwright() as p:
        exe = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
        b = p.chromium.launch(executable_path=exe, args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1920}); pg.goto('file://' + page); pg.wait_for_timeout(700)
        for e, n in zip(pg.query_selector_all('.st'), names): e.screenshot(path=os.path.join(out, n + '.png'))
        b.close()
    print(len(names), 'stories')
