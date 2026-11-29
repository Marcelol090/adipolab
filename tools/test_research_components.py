"""Browser contracts for component-driven grid, carousel and session-only switch."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import functools,threading
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch()
  for scheme in ("light","dark"):
   for width in (320,390,768,1440):
    page=browser.new_page(viewport={"width":width,"height":850},color_scheme=scheme,reduced_motion="no-preference")
    errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(f"http://127.0.0.1:{server.server_port}/cycle-review.html#interpretation")
    expect(page.locator("#interpretation")).to_be_visible()
    rail=page.locator("#topic-rail")
    expect(rail.locator("a")).to_have_count(3)
    card=rail.locator("a").first
    before=card.evaluate("(e)=>getComputedStyle(e).backgroundColor")
    card.hover()
    page.wait_for_function("(before)=>getComputedStyle(document.querySelector('#topic-rail a')).backgroundColor!==before",arg=before)
    card.focus()
    page.keyboard.press("Tab")
    second=rail.locator("a").nth(1)
    expect(second).to_be_focused()
    expect(second).to_have_css("outline-style","solid")
    art=page.locator("#interpretation .story .illustration")
    if page.evaluate("CSS.supports('(animation-timeline:view()) and (animation-range:entry)')"):
     expect(art).to_have_css("animation-name","document-art-drift")
    page.locator(".reading-settings summary").click()
    sw=page.locator("#motion-switch")
    expect(sw).to_have_attribute("aria-checked","false")
    sw.focus();page.keyboard.press("Space")
    expect(sw).to_have_attribute("aria-checked","true")
    assert page.evaluate("document.documentElement.hasAttribute('data-reduce-motion')")
    expect(art).to_have_css("animation-name","none")
    rail.evaluate("(e)=>e.scrollTo({left:0,behavior:'instant'})")
    assert page.evaluate("localStorage.length===0 && sessionStorage.length===0")
    if width<=390:
     expect(page.locator(".rail-controls")).to_be_visible()
     assert rail.evaluate("(e)=>['inline','inline proximity'].includes(getComputedStyle(e).scrollSnapType)")
     assert rail.evaluate("(e)=>e.scrollWidth>e.clientWidth")
     assert rail.evaluate("(e)=>e.firstElementChild.getBoundingClientRect().width/e.clientWidth>=0.80"), "rail track collapsed"
     for card in rail.locator("a").all():
      assert card.evaluate("(e)=>{const r=e.getBoundingClientRect();return [...e.querySelectorAll('strong,small')].every(t=>{const range=document.createRange();range.selectNodeContents(t);return [...range.getClientRects()].every(b=>b.left>=r.left-1&&b.right<=r.right+1)})}"), "text escapes card"
     page.locator("[data-rail-step='1']").click()
     page.wait_for_function("document.getElementById('topic-rail').scrollLeft>5")
     expect(page.locator("#rail-position-text")).to_have_text("2 de 3 assuntos")
     page.locator("[data-rail-step='1']").click()
     expect(page.locator("#rail-position-text")).to_have_text("3 de 3 assuntos")
     expect(page.locator("[data-rail-step='1']")).to_be_disabled()
     page.locator("[data-rail-step='-1']").click()
     expect(page.locator("#rail-position-text")).to_have_text("2 de 3 assuntos")
     page.locator("[data-rail-step='-1']").click()
     page.wait_for_function("document.getElementById('topic-rail').scrollLeft<3")
     expect(page.locator("#rail-position-text")).to_have_text("1 de 3 assuntos")
    else:
     expect(page.locator(".rail-controls")).to_be_hidden()
     expect(page.locator("#rail-position")).to_be_hidden()
     ys=[a.locator("strong").bounding_box()["y"] for a in rail.locator("a").all()]
     assert max(ys)-min(ys)<2,ys
     assert rail.evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
     assert rail.locator("a").first.evaluate("(e)=>getComputedStyle(e).gridTemplateRows.startsWith('subgrid')")
     heights=[a.bounding_box()["height"] for a in rail.locator("a").all()]
     assert max(heights)-min(heights)<2,heights
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.locator('.nav a[href="#audit"]').click()
    expect(page.locator("#audit")).to_be_visible()
    for card in page.locator(".audit-summary article").all():
     assert card.evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
    page.locator('.nav a[href="#history"]').click()
    expect(page.locator(".cycle-list button")).to_have_count(10)
    expect(page.locator(".cycle-list button[aria-pressed=true]")).to_have_count(1)
    assert all(button.bounding_box()["height"] >= 44 for button in page.locator(".cycle-list button").all())
    assert not errors,errors
    page.close()
  page=browser.new_page(reduced_motion="reduce")
  page.goto(f"http://127.0.0.1:{server.server_port}/cycle-review.html")
  page.locator(".reading-settings summary").click()
  expect(page.locator("#motion-switch")).to_be_disabled()
  expect(page.locator("#motion-switch")).to_have_attribute("aria-checked","true")
  browser.close()
finally:server.shutdown();server.server_close()
print("PASS carousel, subgrid, responsive geometry and switch across eight viewport/theme combinations")
