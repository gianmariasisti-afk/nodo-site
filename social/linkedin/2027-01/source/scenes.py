import sys; sys.path.insert(0,"/tmp/cap")
from rec import *
FIVE=["grids-package","ets-review","savings-investments-union","public-procurement-act","cap-2028-2034"]
async def menu(r,item,w=1.0): await r.tap("document.getElementById('nxOpen')",.7); await r.tap(T(item,"button,a"),w)
async def s04(r):
    await r.hold(.5); await r.tap("document.getElementById('nxOpen')",.7); await r.tap("document.getElementById('nxTog')",.6); await r.tap("[...document.querySelectorAll('#nxSub button,#nxSub a')].find(e=>/Council/.test(e.textContent))",1.1); await r.scroll(430,1.6); await r.hold(3); await r.scroll(800,1.4); await r.hold(1.6)
async def s06(r):
    await r.hold(.5); await menu(r,"Calendar",1.2); await r.scroll(330,2); await r.hold(1.6); await r.scroll(640,1.5); await r.hold(.6)
    await r.tap("[...document.querySelectorAll('button')].find(e=>e.getClientRects().length&&e.textContent.includes('18–24 Jan'))",1.6)
    await r.tap("[...document.querySelectorAll('button')].find(e=>e.getClientRects().length&&e.textContent.includes('25–31 Jan'))",.8); await r.scroll(900,1.2); await r.hold(1.8)
async def s08(r):
    await r.hold(.7); await r.tap("document.getElementById('hq')",.4); await r.type("ELV"); await r.hold(2.3)
    for q,h in (("CBAM",2.2),("clock change",2.6)):
        await r.pg.evaluate("document.getElementById('hq').select()"); await r.hold(.15)
        await r.pg.keyboard.insert_text(q)
        await r.hold(h)
async def openfile(pg,click,fid,y=0):
    await pg.evaluate("document.getElementById('nxOpen').click()"); await pg.wait_for_timeout(600); await click("Your files",1200)
    await pg.evaluate(f"(()=>{{const e=[...document.querySelectorAll('[data-file=\"{fid}\"]')].find(x=>x.getClientRects().length);e.click()}})()"); await pg.wait_for_timeout(1800)
    await pg.evaluate("document.activeElement&&document.activeElement.blur()"); await pg.evaluate(f"__sc().scrollTo(0,{y})"); await pg.wait_for_timeout(500)
TAB=lambda t:f"[...document.querySelectorAll('button')].find(e=>e.getClientRects().length&&e.textContent.trim()==='{t}')"
async def s18(r):
    await r.hold(2.2); await r.scroll(650,1.4); await r.hold(2.2); await r.tap(TAB("Commission"),2.2); await r.tap(TAB("Council"),2.4)
async def s25(r):
    await r.hold(1.6); await r.scroll(650,1.6); await r.hold(2.2); await r.tap(TAB("Commission"),2.6); await r.tap(TAB("Council"),2.4)
async def s20(r):
    await r.hold(1); await r.tap(T("Add a person to this file","button,a"),.8,500); await r.type("Roswall"); await r.hold(1.1)
    await r.tap("[...document.querySelectorAll('button,a,[role=button]')].find(e=>e.getClientRects().length&&/Jessika Roswall/.test(e.textContent+(e.getAttribute('aria-label')||'')))",1.0,500)
    await r.tap("[...document.querySelectorAll('button')].find(e=>e.getClientRects().length&&e.textContent.trim()==='To meet')",1.5,200); await r.tap("[...document.querySelectorAll('button')].find(e=>e.getClientRects().length&&/^Yours/.test(e.textContent.trim()))",.8); await r.scroll(560,1); await r.hold(2.4)
async def s29(r):
    await r.hold(1.4); r.cap(1); await r.tap("[...document.querySelectorAll('button')].filter(e=>e.getClientRects().length&&/^(\\W{0,3})$/.test(e.textContent.trim())&&e.getBoundingClientRect().left>330&&e.getBoundingClientRect().top<130)[0]",1.0,400)
    await r.tap(T("Export people","button,a,li"),.9,500); r.cap(2); await r.hold(1.4); await r.tap(T("CSV","label,button,li"),1.0); await r.tap(T("Excel","label,button,li"),2.2)
async def s27(r):
    await r.frame(); await r.scroll("[...document.querySelectorAll('li,button,a')].find(e=>e.getClientRects().length&&/Damian Boeselager/.test(e.textContent)&&e.getBoundingClientRect().height<200)",.2); 
    y=await r.pg.evaluate("__sc().scrollTop"); await r.scroll(y-200,.2); await r.hold(.4)
G=["grids-package","cap-2028-2034","savings-investments-union"]
def O(f,y): return lambda pg,c: openfile(pg,c,f,y)
ALL={
 "jan18":("nodo-2027-01-18-grids-package.mp4","2027-01-18T08:30:00+01:00",G,"Who is on a file",["Who is on the Grids Package."],s18,False,O("grids-package",300)),
 "jan20":("nodo-2027-01-20-add-anyone.mp4","2027-01-20T08:30:00+01:00",G,"Your list",["Add anyone to your file."],s20,False,O("cap-2028-2034",300)),
 "jan25":("nodo-2027-01-25-cap.mp4","2027-01-25T08:30:00+01:00",G,"Who is on a file",["The CAP, person by person."],s25,False,O("cap-2028-2034",0)),
 "jan27":("nodo-2027-01-27-also-on.png","2027-01-27T08:30:00+01:00",G,"Who is on a file",["Same MEP, other files."],s27,True,O("savings-investments-union",600)),
 "jan29":("nodo-2027-01-29-export.mp4","2027-01-29T08:30:00+01:00",G,"Export",["Open any file.","More, then Export people.","Excel or CSV, built on your phone."],s29,False,O("cap-2028-2034",0)),

 "jan04":("nodo-2027-01-04-presidency.mp4","2027-01-04T08:30:00+01:00",["grids-package","digital-euro","cap-2028-2034"],"Council",["Lithuania holds the Council Presidency."],s04,False,None),
 "jan06":("nodo-2027-01-06-five-dates.mp4","2027-01-06T08:30:00+01:00",FIVE,"Calendar",["January, file by file."],s06,False,None),
 "jan08":("nodo-2027-01-08-nicknames.mp4","2027-01-08T08:30:00+01:00",FIVE,"Search",["Search the way Brussels talks."],s08,False,None),
}
if __name__=="__main__":
    async def main():
        async with async_playwright() as p:
            for k in sys.argv[1:]:
                a=ALL[k]; await make(p,a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7])
    asyncio.run(main())
