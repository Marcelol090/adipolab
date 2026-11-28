"""Public cycle-review layout regression; no private data."""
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
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in (320,390,768,1440):
            for scheme in ("light","dark"):
                c=browser.new_context(viewport={"width":width,"height":850},color_scheme=scheme,reduced_motion="reduce")
                page=c.new_page()
                errors=[]; external=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                def route(r):
                    if r.request.url.startswith(base+"/"):r.continue_()
                    else:external.append(r.request.url);r.abort()
                page.route("**/*",route)
                page.goto(base+"/cycle-review.html")
                expect(page.locator("[data-cycle]")).to_have_count(10)
                for n in range(10):
                    b=page.locator(f'[data-cycle="{n}"]')
                    b.click()
                    expect(b).to_have_attribute("aria-pressed","true")
                    expect(page.locator('[data-cycle][aria-pressed="true"]')).to_have_count(1)
                    expect(page.locator("#record-cycle")).to_have_text(f"C{n}")
                    expect(page.locator("#cycle-number")).to_have_text(f"C{n}")
                    assert b.bounding_box()["height"]>=44
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),f"overflow {width}/{scheme}"
                assert page.evaluate("localStorage.length===0 && sessionStorage.length===0")
                assert not errors and not external
                page.locator(".nav a").last.click()
                expect(page.locator("#interpretation")).to_be_visible()
                page.locator("details summary").first.click()
                expect(page.locator("details").first).to_have_attribute("open","")
                c.close()
                print(f"PASS {width}px {scheme}")
        browser.close()
finally:
    server.shutdown();server.server_close()
