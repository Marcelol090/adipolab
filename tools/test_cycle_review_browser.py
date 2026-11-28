"""Public cycle review UI regression; no private inputs or clinical data."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import threading, functools
from playwright.sync_api import sync_playwright, expect
root=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}"
def luminance(s):
    if len(s)==4 and s.startswith("#"): s="#"+"".join(ch*2 for ch in s[1:])
    assert len(s)==7 and s.startswith("#"), repr(s)
    rgb=[int(s[i:i+2],16)/255 for i in (1,3,5)]
    return sum(w*(v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722),rgb))
def contrast(a,b):
    x,y=sorted((luminance(a),luminance(b)))
    return (y+.05)/(x+.05)
def check_layout(page,width,scheme):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),f"overflow {width}/{scheme}"
    for art in page.locator(".screen:visible .illustration").all():
        box=art.bounding_box()
        assert box and abs(box["width"]/box["height"]-1)<.025,"illustration aspect ratio"
    for img in page.locator(".screen:visible img").all():
        assert img.evaluate("(i)=>i.complete && i.naturalWidth>0"), img.get_attribute("src")
    assert page.locator(".nav a").first.bounding_box()["height"]>=44
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in (320,390,768,1440):
            for scheme in ("light","dark"):
                c=browser.new_context(viewport={"width":width,"height":850},color_scheme=scheme,reduced_motion="reduce")
                page=c.new_page()
                errors=[];external=[];failed=[]
                page.on("response",lambda r:failed.append(r.url) if r.status>=400 else None)
                page.on("pageerror",lambda e:errors.append(str(e)))
                def route(r):
                    if r.request.url.startswith(base+"/"):r.continue_()
                    else:external.append(r.request.url);r.abort()
                page.route("**/*",route)
                page.goto(base+"/cycle-review.html")
                expect(page.locator("#overview")).to_be_visible()
                expect(page.locator(".editorial-card")).to_have_count(2)
                expect(page.locator(".overview-bento")).to_have_css("display","grid")
                columns=page.locator(".overview-bento").evaluate("(e)=>getComputedStyle(e).gridTemplateColumns.split(/ +/).length")
                assert columns==(4 if width<680 else 12),(width,columns)
                if width>=680:
                    main=page.locator(".snapshot-feature").bounding_box()
                    cards=page.locator(".editorial-grid").bounding_box()
                    assert main["x"]+main["width"]<cards["x"],(main,cards)
                else:
                    main=page.locator(".snapshot-feature").bounding_box()
                    cards=page.locator(".editorial-grid").bounding_box()
                    assert main["y"]+main["height"]<cards["y"],(main,cards)
                expect(page.locator(".snapshot-action")).to_have_attribute("href","./evidence.html")
                expect(page.locator(".snapshot-main strong")).to_have_text("1.409")
                assert page.locator(".snapshot-action").bounding_box()["y"]+44 < 680, (width,scheme)
                assert page.locator(".editorial-grid").bounding_box()["y"] < 700,(width,scheme)
                assert page.locator(".editorial-grid").evaluate("(e)=>getComputedStyle(e).gap")==("8px" if width<351 else "12px" if width<680 else "16px")
                expect(page.locator(".snapshot-feature")).to_have_css("border-radius","26px")
                expect(page.locator(".catalog-art .glyph-document")).to_have_count(1)
                expect(page.locator(".editorial-emblem .ui-glyph")).to_have_count(2)
                for glyph in page.locator(".editorial-emblem .ui-glyph").all():
                    assert glyph.evaluate("(e)=>getComputedStyle(e).maskImage.includes('phosphor/')")
                if width<680:
                    titles=[e.bounding_box()["y"] for e in page.locator(".editorial-copy h3").all()]
                    assert max(titles)-min(titles)<1,titles
                    assert page.locator(".editorial-card").first.evaluate("(e)=>getComputedStyle(e).gridTemplateRows.startsWith('subgrid')")
                for card in page.locator(".editorial-card,.snapshot-feature").all():
                    assert card.evaluate("(e)=>{const r=e.getBoundingClientRect();return [...e.querySelectorAll('h2,h3,p,strong')].every(t=>{const range=document.createRange();range.selectNodeContents(t);return [...range.getClientRects()].every(b=>b.left>=r.left-1&&b.right<=r.right+1)})}"),(width,scheme)
                for fg,bg in (("paper","brand"),):
                    vals=page.evaluate("([a,b])=>[a,b].map(k=>getComputedStyle(document.documentElement).getPropertyValue('--'+k).trim())",[fg,bg])
                    assert contrast(*vals)>=4.5,(width,scheme,fg,bg)
                expect(page.locator(".editorial-card").first).to_have_css("border-radius","20px")
                if scheme=="light":
                    assert page.locator(".editorial-card").first.evaluate("(e)=>getComputedStyle(e).boxShadow")!="none"
                else:
                    expect(page.locator(".editorial-card").first).to_have_css("box-shadow","none")
                if width<=390:
                    dock=page.locator(".research-dock").bounding_box()
                    for card in page.locator(".editorial-card").all():
                        box=card.bounding_box()
                        assert box["y"]+box["height"]<=dock["y"],("card obscured",width,scheme,box,dock)
                expect(page.locator(".nav .nav-symbol")).to_have_count(4)
                for glyph in page.locator(".nav .nav-symbol").all():
                    assert glyph.evaluate("(i)=>getComputedStyle(i).maskImage.includes('phosphor/')")
                    assert glyph.bounding_box()["width"]==24
                assert page.locator(".nav img").count()==0
                for fg,bg in (("ink","bg"),("ink","paper"),("muted","bg"),("muted","paper"),("brand","paper"),("brand","bg"),("brand","active"),("muted","nav-bg"),("rose-ink","rose"),("lilac-ink","lilac"),("mint-ink","mint"),("peach-ink","peach"),("warn","warnbg")):
                    vals=page.evaluate("([a,b])=>[a,b].map(k=>getComputedStyle(document.documentElement).getPropertyValue('--'+k).trim())",[fg,bg])
                    assert contrast(*vals)>=4.5,(scheme,fg,bg,contrast(*vals))
                for tab in ("overview","history","interpretation","audit"):
                    page.locator(f'.nav a[href="#{tab}"]').click()
                    expect(page.locator(f"#{tab}")).to_be_visible()
                    expect(page.locator(".screen:visible")).to_have_count(1)
                    assert page.locator(".screen:visible").get_attribute("data-entering") is None
                    expect(page.locator(f'.nav a[href="#{tab}"]')).to_have_attribute("aria-current","page")
                    active=page.locator('.nav a[aria-current="page"] .nav-symbol')
                    assert active.evaluate("(e)=>getComputedStyle(e).maskImage.includes('-fill.svg')")
                    for glyph in page.locator('.nav a:not([aria-current]) .nav-symbol').all():
                        assert glyph.evaluate("(e)=>!getComputedStyle(e).maskImage.includes('-fill.svg')")
                    page.wait_for_function("window.scrollY < 2")
                    assert page.locator(".top").bounding_box()["y"]>=0, (tab,width,scheme)
                    check_layout(page,width,scheme)
                page.locator('.nav a[href="#history"]').click()
                page.locator(".skip").focus()
                page.keyboard.press("Enter")
                expect(page.locator("#history-title")).to_be_focused()
                assert page.evaluate("location.hash")=="#history"
                expect(page.locator("[data-cycle]")).to_have_count(10)
                for n in range(10):
                    b=page.locator(f'[data-cycle="{n}"]')
                    b.click()
                    expect(b).to_have_attribute("aria-pressed","true")
                    expect(page.locator('[data-cycle][aria-pressed="true"]')).to_have_count(1)
                    expect(page.locator("#record-cycle")).to_have_text(f"C{n}")
                    expect(page.locator("#cycle-number")).to_have_text(f"C{n}")
                    expect(page.locator("#selected-archive")).to_have_attribute("src",f"./assets/adipolab-v4/04-cycle-identifiers/cycle-c{n}-archive.svg")
                    assert b.bounding_box()["height"]>=44
                page.locator('.nav a[href="#interpretation"]').click()
                expect(page.locator("#interpretation")).to_be_visible()
                expect(page.locator(".topic-list a")).to_have_count(3)
                page.locator("details summary").first.click()
                expect(page.locator("details").first).to_have_attribute("open","")
                page.go_back()
                expect(page.locator("#history")).to_be_visible()
                expect(page.locator("#record-cycle")).to_have_text("C9")
                for tab in ("overview","history","interpretation","audit"):
                    page.goto(base+"/cycle-review.html#"+tab,wait_until="networkidle")
                    expect(page.locator("#"+tab)).to_be_visible()
                    page.wait_for_function("window.scrollY < 2")
                    assert page.locator(".top").bounding_box()["y"]>=0, ("direct",tab,width,scheme)
                assert page.evaluate("localStorage.length===0 && sessionStorage.length===0")
                assert not errors and not external and not failed,(errors,external,failed)
                c.close()
                print(f"PASS four screens, contrast tokens, illustrations, navigation and privacy: {width}px {scheme}")
        browser.close()
finally:
    server.shutdown();server.server_close()
