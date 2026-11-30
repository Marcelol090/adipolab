"""Regression test for the private shell using an ephemeral synthetic AES-GCM payload."""
import base64
import functools
import json
import re
import subprocess
import threading
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
original = (ROOT / "index.html").read_text(encoding="utf-8")
pattern = r'const encrypted=\[.*?\]\.join\(""\);'
iv_pattern = r'const iv=Uint8Array\.from\("[0-9a-f]+"'
base = subprocess.check_output(["git", "-C", str(ROOT), "show", "698cafb998c4d8dd9c2fc17786e9a0ec8c713fb8:index.html"]).decode("utf-8")
for pat in [pattern, iv_pattern]:
    assert re.search(pat, base, re.S).group() == re.search(pat, original, re.S).group(), "Existing ciphertext or IV changed"

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

server = ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}"

def check_mobile_workspace(browser):
    context = browser.new_context(viewport={"width": 390, "height": 844},
                                  is_mobile=True, has_touch=True, reduced_motion="reduce")
    page = context.new_page()
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url + "/index.html")
    legacy = """<!doctype html><html lang="pt-BR"><head><meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>.view{display:none}.view.active{display:block}</style><title>Fixture</title></head>
    <body><header id="topbar" class="topbar"><div class="topbar-inner">
    <span id="topbarTitle">Dieta</span><button id="themeBtn">Tema</button></div></header>
    <main><section class="view active" id="view-dieta" data-title="Dieta"><h1>Arquivo alimentar</h1></section>
    <section class="view" id="view-medidas" data-title="Medidas"><h1 class="page-head">Medidas</h1></section></main>
    <nav class="tabbar"><div class="tabbar-grid"></div></nav>
    <script>
    function switchTab(id) {
      document.querySelectorAll(".view").forEach(view=>view.classList.remove("active"));
      const target = document.getElementById("view-" + id);
      if (target) {
        target.classList.add("active");
        document.getElementById("topbarTitle").textContent = target.dataset.title;
      }
      window.scrollTo(0,0);
    }
    document.getElementById("themeBtn").addEventListener("click",()=>document.documentElement.classList.toggle("dark"));
    </script></body></html>"""
    iv = re.search(r'const iv=Uint8Array\.from\("([0-9a-f]+)"', original).group(1)
    encrypted = page.evaluate("""async ({iv, legacy}) => {
        const bytes = Uint8Array.from(iv.match(/../g), x => parseInt(x,16));
        const key = await crypto.subtle.importKey("raw",new Uint8Array(32).fill(34),"AES-GCM",false,["encrypt"]);
        const result = await crypto.subtle.encrypt({name:"AES-GCM",iv:bytes},key,new TextEncoder().encode(legacy));
        return btoa(String.fromCharCode(...new Uint8Array(result)));
    }""", {"iv": iv, "legacy": legacy})
    fixture = re.sub(pattern, lambda _: "const encrypted=" + json.dumps(encrypted) + ";", original, flags=re.S)
    fixture_url = url + "/index.html?fixture=mobile"
    def open_workspace(tab):
        tab.route(fixture_url, lambda route: route.fulfill(status=200, content_type="text/html; charset=utf-8", body=fixture))
        tab.goto(fixture_url)
        tab.locator("#key").fill("22" * 32)
        tab.locator("#go").click()
        expect(tab.locator("#view-inicio")).to_be_visible()

    def check_geometry(tab, width):
        assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth")
        header = tab.locator("#topbar").bounding_box()
        assert header["y"] == 0 and header["height"] <= 70
        sizes = tab.locator("#private-nav button").evaluate_all("(buttons) => buttons.map(button => button.offsetHeight)")
        assert all(height >= 44 for height in sizes), (width, sizes)

    open_workspace(page)
    check_geometry(page, 390)
    expect(page.locator("#adipolab-c0-review")).to_be_hidden()
    expect(page.locator(".topbar-inner")).to_be_hidden()
    expect(page.locator(".tabbar")).to_be_hidden()
    expect(page.locator("#topbarTitle")).to_have_text("Início")
    for width in (320, 390, 768, 1440):
        with browser.new_context(viewport={"width": width, "height": 844}, is_mobile=width < 768,
                                 has_touch=width < 768, reduced_motion="reduce") as viewport_context:
            tab = viewport_context.new_page()
            open_workspace(tab)
            check_geometry(tab, width)
            tab.locator("#private-nav [data-tab=estudo]").click()
            for i in range(1,10):
                tab.get_by_role("button",name=f"Avançar para C{i}",exact=True).click()
                expect(tab.locator("#private-cycle-picker [aria-pressed=true]")).to_have_text(f"C{i}")
            for i in range(9):
                tab.get_by_role("button",name="Etapa anterior",exact=True).click()
            expect(tab.locator("#private-cycle-picker [aria-pressed=true]")).to_have_text("C0")
    output = ROOT / "artifacts" / "private-reading"
    output.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(output / "mobile-unlocked-home.png"), animations="disabled")
    page.locator('#view-inicio [data-journal-anchor="note-food"]').click()
    iframe = page.frame_locator("iframe.private-journal-frame")
    food = iframe.locator("#note-food")
    expect(food).to_be_visible()
    expect(iframe.locator(".bar")).to_be_hidden()
    page.wait_for_function("""() => {
      const frame = document.querySelector("iframe");
      const field = frame.contentDocument?.querySelector("#note-food");
      if (!field) return false;
      const a = frame.getBoundingClientRect().top + field.getBoundingClientRect().top;
      return a >= document.querySelector(".private-journal-nav").getBoundingClientRect().bottom && a < innerHeight-100;
    }""")
    food.fill("Registro fictício")
    expect(iframe.locator("html")).to_have_attribute("data-session-dirty", "")
    page.locator('#private-nav [data-tab="medidas"]').click()
    expect(page.locator("#view-medidas")).to_be_visible()
    page.locator('#private-nav [data-tab="estudo"]').click()
    expect(page.locator("#private-cycle-picker button")).to_have_count(10)
    page.locator("#private-cycle-picker button").nth(7).click()
    expect(page.locator("#private-cycle-name")).to_have_text("Mensuração regional por imagem")
    expect(page.locator("#private-cycle-journal")).to_be_hidden()
    page.locator('#private-nav [data-tab="mais"]').click()
    page.get_by_text("Estudos e limites", exact=True).click()
    expect(page.locator("#adipolab-c0-review")).to_be_visible()
    page.get_by_role("button", name="Alternar tema").click()
    page.locator('#private-nav [data-tab="diario"]').click()
    expect(food).to_have_value("Registro fictício")
    expect(iframe.locator(".vault-panel")).to_have_css("background-color", "rgb(33, 30, 42)")
    page.locator("#private-exit").click()  # Playwright dismisses the discard confirmation by default.
    expect(page.locator("#view-diario")).to_be_visible()
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("#private-exit").click()
    expect(page.locator("#unlock")).to_be_visible()
    assert not errors, errors
    context.close()

try:
    with sync_playwright() as pw:
        chrome=Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        browser=pw.chromium.launch(headless=True,**({"executable_path":str(chrome)} if chrome.exists() else {}))
        page=browser.new_page()
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(url+"/index.html")
        expect(page.locator("#unlock")).to_be_visible()
        expect(page.locator(".entry-links a[href='./cycle-review.html']")).to_be_visible()
        expect(page.locator(".entry-links .header-symbol")).to_have_count(2)
        for glyph in page.locator(".entry-links .header-symbol").all():
            assert glyph.evaluate("(i)=>getComputedStyle(i).maskImage.includes('phosphor/')")
        expect(page.locator("#adipolab-evidence-notice")).to_have_count(0)
        expect(page.locator(".notice-c0")).to_have_count(0)
        review = page.locator("#adipolab-c0-review")
        expect(review).to_have_count(0)
        # Only synthetic content and a synthetic key, never the user's key.
        iv=re.search(r'const iv=Uint8Array\.from\("([0-9a-f]+)"',original).group(1)
        encrypted=page.evaluate("""async (ivHex) => {
            const iv=Uint8Array.from(ivHex.match(/../g),x=>parseInt(x,16));
            const key=await crypto.subtle.importKey("raw",new Uint8Array(32).fill(17),"AES-GCM",false,["encrypt"]);
            const plain=new TextEncoder().encode('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Fixture</title></head><body><header class="topbar">Synthetic header</header><main id="synthetic">Synthetic fixture</main><nav class="tabbar"><div class="tabbar-grid">Synthetic navigation</div></nav></body></html>');
            const enc=new Uint8Array(await crypto.subtle.encrypt({name:"AES-GCM",iv},key,plain));
            return btoa(String.fromCharCode(...enc));
        }""",iv)
        fixture,count=re.subn(pattern,lambda _: "const encrypted="+json.dumps(encrypted)+";",original,flags=re.S)
        assert count==1
        page.route(url+"/index.html?fixture=1",lambda r:r.fulfill(status=200,content_type="text/html; charset=utf-8",body=fixture))
        page.goto(url+"/index.html?fixture=1")
        page.locator("#key").fill("bad")
        page.locator("#go").click()
        expect(page.locator("#status")).to_contain_text("64")
        page.locator("#key").fill("22"*32)
        page.locator("#go").click()
        expect(page.locator("#status")).to_contain_text("desbloquear")
        expect(page.locator("#adipolab-evidence-notice")).to_have_count(0)
        expect(review).to_have_count(0)
        page.locator("#key").fill("11"*32)
        page.locator("#go").click()
        expect(page.locator("#synthetic")).to_be_visible()
        expect(page.locator("#adipolab-evidence-notice")).to_be_visible()
        expect(review.get_by_role("heading")).to_have_text("C0 · Alimentação, Volufiline e substâncias")
        expect(review.locator("summary")).to_have_count(4)
        assert review.evaluate("(e) => e.compareDocumentPosition(document.querySelector('#synthetic')) & Node.DOCUMENT_POSITION_FOLLOWING")
        volufiline = review.locator("#private-c0-volufiline")
        expect(volufiline.get_by_text("Dados comerciais de contorno do busto")).to_be_visible()
        expect(volufiline.get_by_text("O dossiê da fornecedora", exact=False)).to_be_hidden()
        volufiline.locator("summary").press("Enter")
        expect(volufiline.get_by_text("O dossiê da fornecedora", exact=False)).to_be_visible()
        expect(volufiline).to_contain_text("+2,2% no lado tratado e +0,9% no lado sem tratamento")
        expect(volufiline.get_by_role("link", name="Estudo na patente da Sederma")).to_be_visible()
        expect(page.locator("#adipolab-evidence-notice a[href='/evidence.html']")).to_have_attribute("href","/evidence.html")
        expect(page.locator("#adipolab-evidence-notice a[href='/cycle-review.html']")).to_be_visible()
        c0 = page.locator("#adipolab-evidence-notice a[href='/c0.html']")
        expect(c0).to_be_visible()
        expect(c0).to_have_attribute("rel", "noopener noreferrer")
        with page.expect_popup() as opened:
            c0.click()
        expect(opened.value.locator("#vault-title")).to_have_text("Arquivo protegido")
        expect(opened.value.locator("#baseline")).to_be_hidden()
        expect(opened.value.locator("header a[href='#research-title']")).to_be_visible()
        expect(opened.value.locator("#research-title")).to_be_visible()
        opened.value.close()
        expect(page.locator("#key")).to_have_count(0)
        expect(page.locator("#adipolab-evidence-notice .evidence-notice-heading")).to_be_visible()
        expect(page.locator("#adipolab-evidence-notice .evidence-notice-links")).to_have_css("display","grid")
        for width in (320,390,768,1440):
            page.set_viewport_size({"width":width,"height":850})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            for link in page.locator("#adipolab-evidence-notice a").all():
                assert link.bounding_box()["height"]>=44
        expect(page.locator("link[href=\'/private-chrome.css\']")).to_have_count(1)
        expect(page.locator(".topbar")).to_have_css("background-color","rgb(255, 255, 255)")
        page.evaluate("document.documentElement.classList.add(\'dark\')")
        expect(page.locator(".topbar")).to_have_css("background-color","rgb(38, 32, 45)")
        expect(page.locator(".tabbar")).to_have_css("background-color","rgb(25, 21, 30)")
        # Validate the actual isolated privacy component without exposing private data.
        for dark in (False,True):
            page.evaluate("(dark)=>document.documentElement.classList.toggle('dark',dark)",dark)
            for width in (320,390,768,1440):
                page.set_viewport_size({"width":width,"height":850})
                panel=page.locator("#adipolab-evidence-notice")
                assert panel.evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
                assert review.evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
                for summary in review.locator("summary").all():
                    box = summary.bounding_box()
                    assert box["height"] >= 44, (width, dark, box)
                expect(review).to_have_css("background-color", "rgb(25, 21, 30)" if dark else "rgb(255, 249, 248)")
                for link in panel.locator("a").all():
                    box=link.bounding_box()
                    assert box["height"]>=44,(width,dark,box)
                    assert link.evaluate("(e)=>e.scrollWidth<=e.clientWidth+1"),(width,dark)
                for icon in panel.locator(".notice-action-icon").all():
                    assert icon.evaluate("(e)=>getComputedStyle(e).maskImage.includes('/assets/phosphor/')")
                assert page.locator(".notice-layout").evaluate("(e)=>getComputedStyle(e).display")=="grid"
                # The privacy strip shares the real private palette; the warning remains visible.
                expect(panel.locator(".evidence-notice-heading")).to_contain_text("sem validação clínica")
                expect(panel.locator(".evidence-notice-heading")).to_contain_text("Simulações não comprovam eficácia nem segurança dos nove ciclos.")
                assert panel.locator(".notice-lock").evaluate("(e)=>getComputedStyle(e).color===getComputedStyle(document.documentElement).getPropertyValue('--blue').trim() || getComputedStyle(e).color=== (document.documentElement.classList.contains('dark')?'rgb(206, 186, 255)':'rgb(105, 80, 173)')")
                for link in panel.locator(".evidence-notice-links a").all():
                    expect(link).to_have_css("box-shadow","none")
                    assert link.evaluate("(e)=>{const b=e.getBoundingClientRect();return [...e.querySelectorAll('strong,small')].every(t=>{const r=document.createRange();r.selectNodeContents(t);return [...r.getClientRects()].every(x=>x.left>=b.left-1&&x.right<=b.right+1)})}")
                if width<=390:
                    links=panel.locator(".evidence-notice-links a").all()
                    first,second=[a.bounding_box() for a in links]
                    assert abs(first["y"]-second["y"])<1,(width,dark)
                out=ROOT/"artifacts"/"private-reading"
                out.mkdir(parents=True,exist_ok=True)
                panel.screenshot(path=str(out/f"{width}-{'dark' if dark else 'light'}.png"),animations="disabled")
        page.locator(".notice-return").click()
        expect(page.locator("#unlock")).to_be_visible()
        expect(page.locator("#synthetic")).to_have_count(0)
        expect(review).to_have_count(0)
        expect(page.locator("#key")).to_have_value("")
        assert not errors,errors
        page.close()
        check_mobile_workspace(browser)
        browser.close()
finally:
    server.shutdown()
    server.server_close()
print("PASS AES-GCM, private navigation, embedded C0 draft and theme, and return to locked access")
