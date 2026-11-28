"""Browser QA for the actual published design library."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import threading,functools
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}"
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch()
  for width in (320,390,768,1440):
   for theme in ("light","dark"):
    page=browser.new_page(viewport={"width":width,"height":850},color_scheme=theme)
    errors=[];failed=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("response",lambda r:failed.append(r.url) if r.status>=400 else None)
    page.goto(base+"/design-library.html")
    expect(page.locator("figure")).to_have_count(78)
    expect(page.locator("#asset-count")).to_have_text("78 assets")
    page.evaluate("""async()=>{await Promise.all([...document.querySelectorAll("figure img")].map(i=>{i.loading="eager";return i.decode()}))}""")
    assert page.evaluate("Array.from(document.querySelectorAll('figure img')).every(i=>i.complete&&i.naturalWidth>0)")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.locator("#asset-category").select_option("01-food")
    expect(page.locator("#asset-count")).to_have_text("12 assets")
    page.locator("#asset-search").fill("maca")
    expect(page.locator("#asset-count")).to_have_text("1 assets")
    page.locator("#asset-search").fill("")
    page.locator("#asset-category").select_option("all")
    expect(page.locator("#asset-count")).to_have_text("78 assets")
    assert not errors and not failed,(errors,failed)
    page.close()
  browser.close()
finally:server.shutdown();server.server_close()
print("PASS 78 images, filters and overflow in 8 viewport/theme combinations")
