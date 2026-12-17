import asyncio, json, os, sys, mimetypes, datetime
from playwright.async_api import async_playwright
BASE="http://localhost:8766/"; GH="https://gianmariasisti-afk.github.io/nodo-data/"; SITE="/tmp/cap/site/"
HELP=r"""
window.__txt=(t,sel="button,a,[role=button],[role=option],li,label,span,h2,h3,b")=>[...document.querySelectorAll(sel)].find(e=>e.offsetParent!==null&&(e.textContent||"").trim().includes(t));
window.__fill=(el,v)=>{if(!el)return;el.value=v;el.dispatchEvent(new Event("input",{bubbles:true}));el.dispatchEvent(new Event("change",{bubbles:true}));};
window.__step=(ms)=>{for(const a of document.getAnimations()){try{if(!a.__s){a.__s=1;a.pause();a.__t=(a.currentTime||0);}a.__t+=ms;const e=a.effect&&a.effect.getComputedTiming();if(e&&isFinite(e.endTime)&&a.__t>=e.endTime){a.finish();}else a.currentTime=a.__t;}catch(x){}}};
"""
async def route(r):
    p=SITE+r.request.url[len(GH):].split("?")[0]
    if os.path.isfile(p): await r.fulfill(path=p,content_type=mimetypes.guess_type(p)[0] or "application/octet-stream")
    else: await r.fulfill(status=404,body="")
async def open_app(p,clock,follow,seen=None,dsf=3):
    b=await p.chromium.launch(args=["--hide-scrollbars"])
    c=await b.new_context(viewport={"width":402,"height":874},device_scale_factor=dsf,is_mobile=True,has_touch=True,locale="en-GB",timezone_id="Europe/Brussels",color_scheme="light",service_workers="block")
    await c.route(GH+"**",route); await c.add_init_script(HELP)
    pg=await c.new_page()
    cdp=await c.new_cdp_session(pg)
    try: await cdp.send("Emulation.setSafeAreaInsetsOverride",{"insets":{"top":59,"topMax":59,"bottom":34,"bottomMax":34,"left":0,"right":0}})
    except Exception as e: print("safe area",e)
    t=datetime.datetime.fromisoformat(clock)
    await pg.clock.install(time=t)
    await pg.goto(BASE+"index.html"); await pg.wait_for_timeout(2500)
    async def click(t,w=1200):
        ok=await pg.evaluate("(t)=>{const e=__txt(t,'button,a');if(e){e.click();return true}return false}",t); await pg.wait_for_timeout(w); return ok
    await click("Continue with Google")
    await pg.evaluate("""()=>{__fill(document.querySelector("input[placeholder='First and last name']"),"Claire Martin");__fill(document.querySelector("input[type=email]"),"claire.martin@example.eu");const b=[...document.querySelectorAll("button")].find(b=>b.offsetParent&&/^Continue/.test(b.textContent.trim()));b&&b.click();}""")
    await pg.wait_for_timeout(1500)
    for t in ["Open Today","Skip tour","Skip","Not now"]: await click(t,900)
    await pg.evaluate("([f,s])=>{localStorage.setItem('nodo.follow',JSON.stringify(f));localStorage.setItem('nodo.today.seen',s)}",[follow,seen or clock[:8]+"01T09:00:00.000Z"])
    await pg.reload(); await pg.wait_for_timeout(3000)
    for t in ["Skip tour","Not now"]: await click(t,700)
    return b,pg,click
