import asyncio,sys,base64,subprocess,math,urllib.parse,io
sys.path.insert(0,"/tmp/cap")
from cap import *
import cv2, numpy as np
SW,SH,SX,SY=470,1022,304,299
FPS=30
def mask():
    m=np.zeros((SH*4,SW*4),np.uint8); r=70*4
    cv2.rectangle(m,(r,0),(SW*4-r,SH*4),255,-1); cv2.rectangle(m,(0,r),(SW*4,SH*4-r),255,-1)
    for x in(r,SW*4-r-1):
        for y in(r,SH*4-r-1): cv2.circle(m,(x,y),r,255,-1)
    return cv2.resize(m,(SW,SH),interpolation=cv2.INTER_AREA)[...,None].astype(np.float32)/255
MASK=mask()
SCR=r"""window.__sc=()=>{let e=document.elementFromPoint(200,600);while(e&&e!==document.body&&e!==document.documentElement){const s=getComputedStyle(e);if(e.scrollHeight>e.clientHeight+20&&/(auto|scroll)/.test(s.overflowY))return e;e=e.parentElement}return document.scrollingElement};"""
class Rec:
    def __init__(s,pg,bgs,over,out,png=False):
        s.pg=pg; s.bgs=bgs; s.bg=bgs[0]; s.o=over; s.n=0; s.tapv=None; s.last=None; s.png=png; s.out=out
        if not png:
            s.ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1350","-r",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-crf","15","-preset","medium","-movflags","+faststart",out],stdin=subprocess.PIPE)
    def comp(s,img):
        im=cv2.resize(img,(SW,SH),interpolation=cv2.INTER_AREA).astype(np.float32)
        if s.tapv:
            x,y,k=s.tapv; a=np.zeros((SH,SW),np.uint8); cv2.circle(a,(int(x*SW/402),int(y*SW/402)),int(20+10*k),255,-1,cv2.LINE_AA); a=(a/255.*.42*(1-k))[...,None]; im=im*(1-a)+np.array([184,160,40.])*a
        oa=s.o[...,3:]/255.; im=im*(1-oa)+s.o[...,:3]*oa
        f=s.bg.copy(); r=f[SY:SY+SH,SX:SX+SW]; f[SY:SY+SH,SX:SX+SW]=(r*(1-MASK)+im*MASK+.5).astype(np.uint8); return f
    async def frame(s):
        await s.pg.clock.run_for(33); await s.pg.evaluate("__step(33.3)")
        b=await s.pg.screenshot(type="jpeg",quality=96,animations="allow",caret="initial")
        f=s.comp(cv2.imdecode(np.frombuffer(b,np.uint8),1)); s.last=f
        if not s.png: s.ff.stdin.write(f.tobytes())
        s.n+=1
        if s.tapv: x,y,k=s.tapv; k+=.1; s.tapv=(x,y,k) if k<1 else None
    async def hold(s,t):
        for _ in range(int(t*FPS)): await s.frame()
    def cap(s,i): s.bg=s.bgs[i]
    async def scroll(s,to,t):
        a=await s.pg.evaluate("__sc().scrollTop")
        if isinstance(to,str): to=a+await s.pg.evaluate(f"(()=>{{const e={to};return e.getBoundingClientRect().top}})()")-120
        n=int(t*FPS)
        for i in range(1,n+1):
            k=i/n; k=k*k*(3-2*k); await s.pg.evaluate(f"__sc().scrollTo({{top:{a+(to-a)*k},behavior:'instant'}})"); await s.frame()
    async def tap(s,js,wait=.9,settle=250):
        r=await s.pg.evaluate(f"(()=>{{const e={js};if(!e)return null;const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}})()")
        if not r: raise Exception("no target "+js)
        s.tapv=(r[0],r[1],0.); 
        for _ in range(4): await s.frame()
        await s.pg.touchscreen.tap(*r); await s.pg.wait_for_timeout(settle); await s.hold(wait)
    async def type(s,t):
        for ch in t: await s.pg.keyboard.type(ch); await s.hold(.2)
    def end(s):
        if s.png: cv2.imwrite(s.out,s.last)
        else: s.ff.stdin.close(); s.ff.wait(); print(s.out,round(s.n/FPS,1),"s")
def T(t,sel="button,a,[role=button],[role=tab],[role=option],li,label"): return f"__txt({json.dumps(t)},{json.dumps(sel)})"
def V(sel): return f"[...document.querySelectorAll({json.dumps(sel)})].find(x=>x.offsetParent||x.getClientRects().length)"
async def make(p,name,clock,follow,pill,caps,fn,png=False,pre=None,seen=None):
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1080,"height":1350}); bgs=[]
    for c in caps:
        await pg.goto("file:///tmp/cap/comp/frame.html?"+urllib.parse.urlencode({"pill":pill,"cap":c})); await pg.wait_for_timeout(400); bgs.append(cv2.imdecode(np.frombuffer(await pg.screenshot(),np.uint8),1))
    await pg.set_viewport_size({"width":470,"height":1022}); await pg.goto("file:///tmp/cap/comp/over.html"); await pg.wait_for_timeout(300); over=cv2.imdecode(np.frombuffer(await pg.screenshot(omit_background=True),np.uint8),-1).astype(np.float32); await b.close()
    b,pg,click=await open_app(p,clock,follow,seen,2); await pg.evaluate(SCR+HELP)
    await pg.evaluate("document.activeElement&&document.activeElement.blur()")
    if pre: await pre(pg,click)
    await pg.evaluate("window.__now=Date.now()"); now=await pg.evaluate("Date.now()"); await pg.clock.pause_at(now/1000+1 if False else datetime.datetime.fromtimestamp(now/1000+1))
    r=Rec(pg,bgs,over,f"/tmp/cap/out/{name}",png)
    await fn(r); r.end(); await b.close()
