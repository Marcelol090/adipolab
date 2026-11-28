"""Capture actual public UI for review. Screenshots contain no private or personal data."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import functools,threading
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root/"artifacts"/"research-workspace-v8";out.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}"
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for name,width,height in (("mobile",390,844),("desktop",1440,1000)):
            for scheme in ("light","dark"):
                context=browser.new_context(viewport={"width":width,"height":height},color_scheme=scheme,reduced_motion="reduce",device_scale_factor=1)
                page=context.new_page()
                for title,route in (("entrada","index.html"),("inicio","cycle-review.html#overview"),("etapas","cycle-review.html#history"),("biblioteca","cycle-review.html#interpretation"),("auditoria","cycle-review.html#audit"),("evidencias","evidence.html")):
                    page.goto(base+"/"+route,wait_until="networkidle")
                    page.evaluate("document.fonts.ready")
                    if route.startswith("cycle-review.html"):
                        page.wait_for_function("window.scrollY < 2")
                        assert page.locator(".top").bounding_box()["y"] >= 0, title
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),(title,width,scheme)
                    page.screenshot(path=str(out/f"{name}-{scheme}-{title}.png"),animations="disabled")
                    if name=="mobile": page.screenshot(path=str(out/f"{name}-{scheme}-{title}-full.png"),full_page=True,animations="disabled")
                context.close()
        browser.close()
finally:server.shutdown();server.server_close()
print("Captured 36 screenshots of six real public routes at two viewport sizes and two themes.")
