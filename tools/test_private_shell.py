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
        browser.close()
finally:
    server.shutdown()
    server.server_close()
print("PASS AES-GCM synthetic unlock, original ciphertext and IV, and in-app C0 food and product review")
