from pathlib import Path
import json,threading,functools,os
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(ROOT)))
thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
base=f"http://127.0.0.1:{server.server_port}"
fixture={"schema":"adipolab.audit-summary.v1","audit_version":"v190","publication_count":10000000,"quarantine_count":1,"registry_links_resolved":10000000,"registry_links_total":10000000,"checks_passed":1,"checks_total":2}
results=[]
try:
    with sync_playwright() as pw:
        chrome=Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        kw={"executable_path":str(chrome)} if chrome.exists() else {}
        browser=pw.chromium.launch(headless=True,**kw)
        for width in [320,390,768,1440]:
            for scheme in ["light","dark"]:
                context=browser.new_context(viewport={"width":width,"height":850},color_scheme=scheme)
                page=context.new_page();errors=[];external=[]
                page.on("pageerror",lambda error:errors.append(str(error)))
                def route(r):
                    if r.request.url.startswith(base+"/"):r.continue_()
                    else:external.append(r.request.url);r.abort()
                page.route("**/*",route)
                page.goto(base+"/evidence.html",wait_until="networkidle")
                expect(page.locator("#snapshot-status")).to_contain_text("não sincronizado automaticamente")
                expect(page.locator(".evidence-hero .hero-art")).to_be_visible()
                expect(page.locator(".research-dock a")).to_have_count(4)
                expect(page.locator(".research-dock a[aria-current=page]")).to_have_attribute("href","./evidence.html")
                assert page.locator(".evidence-hero .hero-art").evaluate("(e)=>getComputedStyle(e).maskImage.includes('phosphor/')")
                expect(page.locator("#filter-status")).to_have_text("10 de 10 seções")
                expect(page.locator("#reader-index li")).to_have_count(10)
                assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--brand').trim().toLowerCase()")==("#59418c" if scheme=="light" else "#d6c4ff"),(width,scheme)
                assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--paper').trim().toLowerCase()")==("#fff" if scheme=="light" else "#211e2a")
                page.locator("#evidence-search").fill("sem correspondencia 123")
                expect(page.locator("#reader-empty")).to_be_visible()
                expect(page.locator("#reader-index li:not([hidden])")).to_have_count(0)
                page.locator("#reader-reset").click()
                expect(page.locator("#evidence-search")).to_be_focused()
                expect(page.locator("#reader-empty")).to_be_hidden()
                page.locator("[data-filter='fontes']").click()
                expect(page.locator("section[data-category=fontes]:visible")).to_have_count(4)
                expect(page.locator("section[data-category=limites]:visible")).to_have_count(0)
                page.locator("[data-filter='all']").click()
                page.locator("#evidence-search").fill("proveniencia")
                expect(page.locator("#filter-status")).to_have_text("1 de 10 seções")
                page.locator("#evidence-search").fill("Volufiline")
                expect(page.locator("#nutrition-audit")).to_be_visible()
                expect(page.locator("#filter-status")).to_have_text("1 de 10 seções")
                page.locator("#evidence-search").fill("")
                expect(page.locator("#filter-status")).to_have_text("10 de 10 seções")
                assert page.locator("[data-metric=publications]").bounding_box()["y"] < 730,(width,scheme)
                # Normal historical ratio must fit on one line even in the narrowed reader column.
                assert page.locator('[data-metric="links"]').evaluate("""e=>{const r=document.createRange();r.selectNodeContents(e);return r.getClientRects().length===1}"""),(width,scheme)
                before=page.locator('[data-metric="publications"]').inner_text()
                page.locator("#snapshot-file").set_input_files({"name":"synthetic.json","mimeType":"application/json","buffer":json.dumps(fixture).encode()})
                expect(page.locator("#snapshot-status")).to_contain_text("não é autenticada")
                expect(page.locator('[data-metric="publications"]')).to_have_text("10.000.000")
                expect(page.locator('[data-metric="links"]')).to_have_text("10.000.000/10.000.000")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),f"overflow {width}/{scheme}"
                page.locator("#snapshot-file").set_input_files({"name":"invalid.json","mimeType":"application/json","buffer":b'{"patient":"synthetic"}'})
                expect(page.locator("#snapshot-status")).to_contain_text("recusada")
                expect(page.locator('[data-metric="publications"]')).to_have_text("10.000.000")
                page.locator("#snapshot-reset").focus()
                page.keyboard.press("Enter")
                expect(page.locator('[data-metric="publications"]')).to_have_text(before)
                expect(page.locator("#snapshot-status")).to_contain_text("não sincronizado automaticamente")
                # Real index navigation, focus visibility and deep links.
                if width<1050:
                    page.locator("#reader-index summary").click()
                page.locator("#reader-index a[href='#measurement-provenance']").click()
                expect(page.locator("#measurement-provenance h2")).to_be_focused()
                expect(page.locator("#reader-index a[href='#measurement-provenance']")).to_have_attribute("aria-current","location")
                assert page.evaluate("location.hash")=="#measurement-provenance"
                if width<680:
                    h=page.locator("#measurement-provenance h2").bounding_box()
                    dock=page.locator(".research-dock").bounding_box()
                    assert h["y"]>=0 and h["y"]+h["height"]<dock["y"],(h,dock,width)
                if width>=1050:
                    page.locator("#safety-integrity").evaluate("(e)=>e.scrollIntoView({block:'start',behavior:'instant'})")
                    expect(page.locator("#reader-index a[href='#safety-integrity']")).to_have_attribute("aria-current","location")
                    assert page.locator(".reader-index").bounding_box()["y"]>=0
                page.locator("[data-filter='limites']").click()
                page.evaluate("location.hash='#measurements'")
                expect(page.locator("#measurements")).to_be_visible()
                expect(page.locator("#filter-status")).to_have_text("10 de 10 seções")
                assert page.evaluate("localStorage.length===0 && sessionStorage.length===0")
                assert not external and not errors,(external,errors)
                results.append({"width":width,"scheme":scheme,"passed":True})
                context.close()
        browser.close()
finally:server.shutdown();server.server_close()
print(json.dumps({"browser_tests":results,"passed":len(results)},ensure_ascii=True))
