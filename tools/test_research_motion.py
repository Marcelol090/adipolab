"""Exercise normal motion and reduced motion in the public reading workspace."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import functools,threading
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for pref in ("no-preference","reduce"):
   page=b.new_page(viewport={"width":390,"height":844},reduced_motion=pref)
   page.goto(f"http://127.0.0.1:{server.server_port}/cycle-review.html")
   page.evaluate("""()=>{window.observed=[];document.addEventListener('animationstart',e=>{if(e.animationName==='research-enter')window.observed.push(e.target.id)})}""")
   page.locator('.nav a[href="#history"]').click()
   expect(page.locator("#history")).to_be_visible()
   if pref=="no-preference":
    page.wait_for_function("window.observed.includes('history')")
   page.wait_for_function("!document.querySelector('.screen[data-entering]')")
   assert page.evaluate("window.observed.length")==(1 if pref=="no-preference" else 0)
   assert page.locator(".screen:visible").count()==1
   page.close()
  b.close()
finally:server.shutdown();server.server_close()
print("PASS normal and reduced motion; no animation on reduced motion")
