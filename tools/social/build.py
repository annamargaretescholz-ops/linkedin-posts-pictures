# Renders carousels, single cards, LinkedIn PDFs and reels in Anna's black and gold look.
# python3 build.py slides content/x.json outdir "@handle"   |  python3 build.py reels content/reels.json outdir
import json,sys,os,math,subprocess
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__)); IG=os.path.join(H,'..','instagram')
G='#C2A06A';G2='#DCC290';D='#3A342D'
def svg(b): return f'<svg class="mo" viewBox="0 0 300 220" fill="none" stroke="{G}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{b}</svg>'
M={
'line':svg(f'<path d="M10 110H290"/><circle cx="90" cy="58" r="20" fill="{G2}" stroke="none"/><circle cx="210" cy="164" r="20" stroke="{D}"/><path d="M210 132V84M196 98l14-14 14 14"/>'),
'triangle':svg(f'<path d="M150 25L270 195H30Z"/><circle cx="150" cy="25" r="15" fill="{G2}" stroke="none"/><circle cx="270" cy="195" r="15" fill="{G}" stroke="none"/><circle cx="30" cy="195" r="15" fill="{D}" stroke="none"/>'),
'lights':svg(f'<rect x="105" y="8" width="90" height="204" rx="26"/><circle cx="150" cy="48" r="24" fill="#B5533C" stroke="none"/><circle cx="150" cy="110" r="24" stroke="{D}"/><circle cx="150" cy="172" r="24" stroke="{D}"/>'),
'stairs':svg(f'<path d="M15 205H69V165H123V125H177V85H231V45H285" /><circle cx="258" cy="20" r="13" fill="{G2}" stroke="none"/>'),
'loop':svg(f'<path d="M62 60A110 78 0 1 1 48 150"/><path d="M30 134l18 18 20-14"/><circle cx="150" cy="28" r="13" fill="{G2}" stroke="none"/><circle cx="262" cy="110" r="13" fill="{G}" stroke="none"/><circle cx="150" cy="192" r="13" fill="{G}" stroke="none"/>'),
'chat':svg(f'<rect x="15" y="20" width="170" height="78" rx="18"/><rect x="115" y="122" width="170" height="78" rx="18" fill="{G2}" stroke="none"/><path d="M42 50H150M42 70H115"/><path d="M142 152H250M142 172H215" stroke="#0A0A0A"/>'),
'check':svg(f'<rect x="60" y="10" width="180" height="200" rx="12"/><path d="M88 58l12 12 20-24M88 112l12 12 20-24M88 166l12 12 20-24"/><path d="M142 60H212M142 114H212M142 168H190" stroke="{D}"/>'),
'cord':svg(f'<path d="M20 30H280"/><path d="M190 30V140"/><circle cx="190" cy="158" r="18" fill="{G2}" stroke="none"/><path d="M20 200H280" stroke="{D}"/><rect x="40" y="172" width="42" height="28" rx="4"/><rect x="104" y="172" width="42" height="28" rx="4"/>'),
'hands':svg(f'<circle cx="75" cy="110" r="56"/><circle cx="225" cy="110" r="56" stroke="{G2}"/><path d="M100 110H200M184 94l16 16-16 16"/>'),
'clock':svg(f'<circle cx="150" cy="110" r="95"/><path d="M150 50V110L196 138"/><path d="M150 110L104 66" stroke="{G2}" stroke-dasharray="4 10"/>'),
'edge':svg(f'<path d="M10 150L50 60L84 128L128 34L160 142L204 76L236 120L290 40"/><path d="M10 205H290" stroke="{D}"/><circle cx="128" cy="34" r="11" fill="{G2}" stroke="none"/><circle cx="160" cy="142" r="11" fill="{G}" stroke="none"/>'),
'voice':svg(f'<circle cx="60" cy="110" r="20" fill="{G2}" stroke="none"/><path d="M104 70a56 56 0 0 1 0 80M142 45a92 92 0 0 1 0 130M180 20a128 128 0 0 1 0 180"/>'),
'shield':svg(f'<path d="M150 12L240 46V108C240 160 200 192 150 210C100 192 60 160 60 108V46Z"/><path d="M112 108l28 28 50-58" stroke="{G2}"/>'),
'bars':svg(f'<path d="M20 205H285"/><rect x="45" y="118" width="60" height="87" fill="{D}" stroke="none"/><rect x="185" y="22" width="60" height="183" fill="{G2}" stroke="none"/>'),
'':''}
def ft(tag,h): return f'<div class="foot"><span>{tag}</span><span>{h}</span></div>'
def P(l): return ''.join(f'<p>{x}</p>' for x in l)
def slide(s,k,n,h):
    t=s[0]; no=f'<div class="nn">{k} / {n}</div>' if n>1 else '<div class="nn">&nbsp;</div>'
    if t=='cover': return f'<div class="s cover">{M[s[1]]}<div class="txt"><h1>{s[2]}</h1><p class="sub">{s[3]}</p></div>{ft("Swipe" if n>1 else "",h)}</div>'
    if t=='text': return f'<div class="s story">{no}<div class="fit"><h2>{s[1]}</h2><div class="rule"></div><div class="ls">{P(s[2])}</div></div>{ft(s[3] if len(s)>3 else "",h)}</div>'
    if t=='rows': return f'<div class="s rows">{no}<div class="fit"><h2>{s[1]}</h2><div class="rw">'+''.join(f'<div><strong>{a}</strong><span>{b}</span></div>' for a,b in s[2])+f'</div></div>{ft(s[3] if len(s)>3 else "",h)}</div>'
    if t=='vs': return f'<div class="s rows">{no}<div class="fit"><h2>{s[1]}</h2><div class="vs2"><div><h3>{s[2][0]}</h3>{P(s[2][1:])}</div><div><h3>{s[3][0]}</h3>{P(s[3][1:])}</div></div></div>{ft(s[4] if len(s)>4 else "",h)}</div>'
    if t=='prompt': return f'<div class="s rows">{no}<div class="fit"><h2>{s[1]}</h2><div class="pb"><em>{"PROMPT ZUM KOPIEREN" if any(w in " ".join(s[2])+" " for w in (" nicht"," meine","Nenne","Liste")) else "COPY THIS PROMPT"}</em>{P(s[2])}</div></div>{ft(s[3] if len(s)>3 else "",h)}</div>'
    if t=='card': return f'<div class="s cd">{M[s[1]]}<div class="txt"><h1>{s[2]}</h1><p class="sub">{s[3]}</p></div>{ft(s[4] if len(s)>4 else "",h)}</div>'
    if t=='cta':
        a='<div class="act"><span>Save</span><span>Share</span><span>Follow</span></div>' if h.startswith('@') else ''
        return f'<div class="s cta">{no}<div class="fit"><div class="stmt">{s[1]}</div>{a}</div>{ft("",h)}</div>'
    raise ValueError(t)
CSS=open(os.path.join(IG,'style.css')).read()+'''
.mo{width:540px;position:absolute;right:100px;top:110px}
.nn{font-size:24px;color:#C2A06A;font-weight:500}
.cover h1{font-size:112px}.cover .sub{max-width:860px}
.story h2{margin-top:110px;font-size:80px}.story .ls p{font-size:39px}
.rows h2{font-size:70px;margin-top:50px;line-height:1.05;max-width:880px}
.rw{margin-top:46px;border-top:2px solid #C2A06A}.rw div{padding:22px 0;border-bottom:1px solid #2A2724}
.rw strong{display:block;font-family:CG;font-weight:500;font-size:46px;line-height:1.12;color:#DCC290}
.rw span{display:block;font-size:31px;line-height:1.4;color:#D7D0C3;margin-top:8px}
.vs2 p{font-size:33px}.vs2 h3{font-size:54px}
.pb{margin-top:46px;background:#171512;border:1.5px solid #C2A06A;border-radius:18px;padding:40px 44px}
.pb em{font-style:normal;font-size:22px;letter-spacing:.14em;color:#C2A06A;font-weight:500}
.pb p{font-size:33px;line-height:1.45;margin:22px 0 0;color:#F4EFE6}
.cd .mo{left:100px;right:auto}.cd .txt{position:absolute;left:100px;right:100px;bottom:200px}
.cd h1{font-size:104px}.cd .sub{font-size:37px;line-height:1.45;color:#D7D0C3;margin:40px 0 0;max-width:860px}
.r{width:1080px;height:1920px;background:#0A0A0A;color:#F4EFE6;position:relative;overflow:hidden;font-family:MR;font-weight:300;box-sizing:border-box;padding:210px 90px 0}
.r .w{height:1230px;display:flex;flex-direction:column;justify-content:center;position:relative;z-index:1}
.r .bg .mo{position:absolute;right:-60px;top:auto;bottom:60px;width:760px;opacity:.13;margin:0}
.r .w .mo{position:static;width:520px;display:block;margin-bottom:70px}
.r .it{margin-bottom:44px}.r .big{font-family:CG;font-size:134px;line-height:1.04}
.r .huge{font-family:CG;font-size:330px;line-height:.95;color:#DCC290}
.r .sm{font-size:60px;line-height:1.4;color:#D7D0C3}.r .gold{background:#DCC290;color:#0E0C0A;border-radius:16px;padding:40px 48px;font-size:60px;line-height:1.35;font-weight:500}
.r .cut{text-decoration:line-through;text-decoration-color:#C2A06A;text-decoration-thickness:6px;color:#A9A296}
.r .h{position:absolute;left:90px;top:150px;font-size:30px;color:#A9A296}

.fit{position:absolute;left:100px;top:190px;width:880px}.fit h2,.fit .stmt{margin-top:0!important}.fit .rw,.fit .vs2,.fit .pb{margin-top:40px}.fit .cta .act{margin-top:60px}
'''
FIT='''()=>document.querySelectorAll('.fit').forEach(f=>{const S=f.parentElement,top=190,av=S.querySelector('.foot').getBoundingClientRect().top-S.getBoundingClientRect().top-top-40;let z=1;const set=v=>{f.style.zoom=v;f.style.width=(880/v)+'px';f.style.left=(100/v)+'px';f.style.top=(top/v)+'px'};const h=()=>f.getBoundingClientRect().height;while(z<1.62){set(z+.02);if(h()>av||f.scrollWidth>f.clientWidth+1){set(z);break}z+=.02}const sp=av-h();f.style.top=((top+Math.min(sp*.42,260))/z)+'px'})'''
def page(p,w,h):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None,args=['--no-sandbox'])
    return b,b.new_page(viewport={'width':w,'height':h})
def shoot(html,names,out,w,h):
    tmp=os.path.join(IG,'_r.html');open(tmp,'w').write('<html><meta charset=utf-8><style>'+CSS+'</style><body>'+''.join(html))
    bad=[]
    with sync_playwright() as p:
        b,pg=page(p,w,h);pg.goto('file://'+tmp);pg.wait_for_timeout(800);pg.evaluate(FIT)
        bad=pg.evaluate('''()=>[...document.querySelectorAll('.s,.r')].map((s,i)=>{const R=s.getBoundingClientRect();const f=s.querySelector('.foot');const lim=f?f.getBoundingClientRect().top-R.top-16:1460;let m=0,tp=9999,o=false;s.querySelectorAll('h1,h2,h3,p,strong,span,.act,.stmt,.pb,.it').forEach(e=>{if(e.closest('.foot'))return;const r=e.getBoundingClientRect();m=Math.max(m,r.bottom-R.top);if(e.tagName=='H1')tp=r.top-R.top;if(r.right-R.left>1000||e.scrollWidth>e.clientWidth+2&&e.clientWidth>0)o=true});const mo=s.querySelector('.mo');if(mo&&f&&tp<mo.getBoundingClientRect().bottom-R.top+10)o=true;return (m>lim||o)?[i,Math.round(m),Math.round(lim),o]:null}).filter(x=>x)''')
        for e,nm in zip(pg.query_selector_all('.s,.r'),names): e.screenshot(path=os.path.join(out,nm+'.png'))
        b.close()
    os.remove(tmp)
    for x in bad: print('CHECK',names[x[0]],x[1:])
def slides(spec,out,h):
    os.makedirs(out,exist_ok=True);d=json.load(open(spec));H_=[];N=[]
    for nm,sl in d.items():
        for i,s in enumerate(sl,1): H_.append(slide(s,i,len(sl),h));N.append(f'{nm}-{i}')
    shoot(H_,N,out,1080,1350);print(len(N),'slides')
FPS=30
def reels(spec,out,hd='@leadbeyondtheplan'):
    import cv2
    os.makedirs(out,exist_ok=True);fr=os.path.join('/tmp','rf');os.makedirs(fr,exist_ok=True)
    d=json.load(open(spec));HT=[];N=[];T={}
    for nm,sc in d.items():
        T[nm]=[]
        for i,(mo,items) in enumerate(sc):
            for v in range(1,len(items)+1):
                x=''
                for j,it in enumerate(items):
                    c={'#':'huge','~':'sm','!':'gold','-':'big cut'}.get(it[0]);tx=it[1:] if c else it
                    x+=f'<div class="it {c or "big"}" style="opacity:{1 if j<v else 0}">{tx}</div>'
                HT.append(f'<div class="r"><div class="h">{hd}</div><div class="bg">{M[sc[0][0]] if not mo else ""}</div><div class="w">{M[mo]}{x}</div></div>');n=f'{nm}-{i}-{v}';N.append(n)
                w=len(items[v-1].split());T[nm].append((n,0.75+w*0.27+(0.7 if v==len(items) else 0)))
    shoot(HT,N,fr,1080,1920)
    for nm,st in T.items():
        tot=sum(x[1] for x in st);f=os.path.join(out,nm+'.mp4')
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(FPS),'-i','-','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',f],stdin=subprocess.PIPE)
        prev=None;k=0;total=int(tot*FPS)
        for n,du in st:
            im=cv2.imread(os.path.join(fr,n+'.png'));c=int(round(du*FPS))
            for q in range(c):
                a=min(1,(q+1)/9);a=1-(1-a)**3
                F=im.copy() if prev is None or a>=1 else cv2.addWeighted(im,a,prev,1-a,0)
                cv2.rectangle(F,(100,120),(100+int(880*min(1,k/max(1,total-1))),123),(106,160,194),-1)
                p.stdin.write(F.tobytes());k+=1
            prev=im
        p.stdin.close();p.wait();print(nm,round(tot,1),'s')
if __name__=='__main__':
    if sys.argv[1]=='slides': slides(sys.argv[2],sys.argv[3],sys.argv[4])
    else: reels(*sys.argv[2:])
