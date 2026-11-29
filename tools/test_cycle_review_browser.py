"""Public cycle review UI regression; no private inputs or clinical data."""
import base64
import json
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


def check_c0(browser, url, width, scheme, offline=False):
    context = browser.new_context(
        viewport={"width": width, "height": 850}, color_scheme=scheme, accept_downloads=True
    )
    page = context.new_page()
    errors, remote = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: (
        remote.append(request.url) if request.url.startswith(("http:", "https:")) and request.url != url else None
    ))
    page.goto(url)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(page.locator("#download")).to_be_disabled()
    expect(page.locator("#baseline")).to_be_hidden()
    password = page.locator("#vault-password")
    file = page.locator("#local-file")
    vault_status = page.locator("#vault-status")
    phrase = "senha-de-teste-sintetica"

    def choose(name, data):
        file.set_input_files({"name": name, "mimeType": "application/json", "buffer": data})
        page.locator("#open").click()

    def seal(payload, schema):
        return page.evaluate("""async ({phrase, schema, payload}) => {
            const bytes = new TextEncoder();
            const salt = crypto.getRandomValues(new Uint8Array(16));
            const iv = crypto.getRandomValues(new Uint8Array(12));
            const material = await crypto.subtle.importKey("raw", bytes.encode(phrase), "PBKDF2", false, ["deriveKey"]);
            const key = await crypto.subtle.deriveKey(
                {name:"PBKDF2", salt, iterations:600000, hash:"SHA-256"},
                material, {name:"AES-GCM", length:256}, false, ["encrypt"]
            );
            const encrypted = await crypto.subtle.encrypt(
                {name:"AES-GCM", iv, additionalData:bytes.encode(schema)}, key, bytes.encode(JSON.stringify(payload))
            );
            const encode = buffer => btoa(String.fromCharCode(...new Uint8Array(buffer)));
            return {schema, salt:encode(salt), iv:encode(iv), ciphertext:encode(encrypted)};
        }""", {"phrase": phrase, "schema": schema, "payload": payload})

    values = {
        "weight": 84.1, "height": 1.75, "chest": 105, "underbust": 89, "waist": 81,
        "highHip": 106, "lateralHip": 108, "buttocks": 109, "upperThighRight": 61,
        "upperThighLeft": 62, "midThighRight": 52, "midThighLeft": 56,
    }
    baseline = {
        "reportedOn": "2000-01-02", "values": values, "repeat": ["midThighRight", "midThighLeft"],
    }
    fixture = seal({"schema": "adipolab.c0.v2", "baseline": baseline, "records": []}, "adipolab.c0.vault.v2")
    expect(page.locator("#private-attachments")).to_be_hidden()
    password.fill("outro-codigo-de-teste")
    choose("sintetico.json", json.dumps(fixture).encode())
    expect(vault_status).to_contain_text("Senha incorreta ou arquivo alterado")
    expect(page.locator("#baseline")).to_be_hidden()
    expect(page.locator("#download")).to_be_disabled()
    password.fill(phrase)
    page.locator("#open").click()
    expect(vault_status).to_contain_text("Arquivo aberto")
    expect(password).to_have_value("")
    expect(page.locator("#baseline-values dd")).to_have_count(12)
    expect(page.locator("#baseline-values")).to_contain_text("1,75 m")
    expect(page.locator("#baseline-values")).to_contain_text("Meia coxa direita52 cm")
    expect(page.locator("#baseline-source")).to_contain_text("Uma leitura por ponto")
    expect(page.locator("#empty")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    pdf = b"%PDF-1.7\nSynthetic attachment"
    attachment = {"name": "Laudo ficticio.pdf", "type": "application/pdf", "data": base64.b64encode(pdf).decode()}
    payload = {"schema": "adipolab.c0.v3", "baseline": baseline, "records": [], "attachments": [attachment]}
    version = "adipolab.c0.vault.v3"
    invalid = {**payload, "attachments": [{**attachment, "name": "../invalid.pdf"}]}
    password.fill(phrase)
    choose("invalido.json", json.dumps(seal(invalid, version)).encode())
    expect(vault_status).to_contain_text("anexo inválido")
    expect(page.locator("#private-attachments")).to_be_hidden()
    expect(page.locator("#baseline-values dd")).to_have_count(12)
    password.fill(phrase)
    choose("anexos.json", json.dumps(seal(payload, version)).encode())
    attachment_button = page.get_by_role("button", name="Baixar Laudo ficticio.pdf")
    expect(attachment_button).to_be_visible()
    with page.expect_download() as private_download:
        attachment_button.click()
    assert private_download.value.path().read_bytes() == pdf

    page.locator("#date").fill("2000-02-28")
    page.locator("#note-food").fill("Diário fictício em duas linhas\nTexto <b>literal</b>")
    page.locator("#note-topical").fill("Cosmético fictício")
    page.locator("#save").click()
    expect(page.locator("#history")).to_contain_text("Diário fictício")
    expect(page.locator("#history b")).to_have_count(0)
    page.get_by_role("button", name="Editar sessão de 28/02/2000").click()
    expect(page.locator("#note-topical")).to_have_value("Cosmético fictício")
    page.locator("#cancel").click()

    page.locator("#date").fill("2000-02-29")
    page.locator("#hip-1").fill("60,25")
    page.locator("#save").click()
    expect(page.locator("#status")).to_contain_text("duas leituras")
    page.locator("#hip-2").fill("60.75")
    page.get_by_text("Coxas", exact=True).click()
    page.locator("#midThighRight-1").fill("51,6")
    page.locator("#midThighRight-2").fill("52")
    page.locator("#save").click()
    expect(page.locator("#history")).to_contain_text("diferença de 0,5 cm")
    expect(page.locator("#history details.record")).to_have_count(2)
    page.get_by_role("button", name="Editar sessão de 29/02/2000").click()
    page.locator("#hip-2").fill("60,50")
    page.get_by_role("button", name="Salvar correção").click()
    expect(page.locator("#history")).to_contain_text("diferença de 0,25 cm")
    expect(page.locator("#comparison")).to_be_hidden()
    page.locator("#date").fill("2000-03-02")
    page.locator("#hip-1").fill("61,50")
    page.locator("#hip-2").fill("61,75")
    page.locator("#save").click()
    expect(page.locator("#compare-range")).to_have_text("29/02/2000 a 02/03/2000")
    expect(page.locator("#comparison-values")).to_contain_text("+1,25 cm")
    page.locator("#download").click()
    expect(vault_status).to_contain_text("pelo menos 16")
    password.fill(phrase)
    with page.expect_download() as download:
        page.locator("#download").click()
    result = download.value.path().read_bytes()
    exported = json.loads(result)
    assert set(exported) == {"schema", "salt", "iv", "ciphertext"}
    assert exported["schema"] == version
    assert exported["salt"] != fixture["salt"] and exported["iv"] != fixture["iv"]
    assert b"60.25" not in result and b"baseline" not in result and b"records" not in result
    assert b"Laudo ficticio" not in result and "Cosmético fictício".encode() not in result
    if not offline:
        assert page.evaluate("localStorage.length === 0 && sessionStorage.length === 0")

    page.reload()
    expect(page.locator("#empty")).to_be_visible()
    expect(page.locator("#baseline")).to_be_hidden()
    expect(page.locator("#private-attachments")).to_be_hidden()
    damaged = bytearray(base64.b64decode(exported["ciphertext"]))
    damaged[-1] ^= 1
    tampered = {**exported, "ciphertext": base64.b64encode(damaged).decode()}
    password.fill(phrase)
    choose("alterado.json", json.dumps(tampered).encode())
    expect(vault_status).to_contain_text("Senha incorreta ou arquivo alterado")
    expect(page.locator("#baseline")).to_be_hidden()
    choose("sintetico.json", result)
    expect(page.locator("#history")).to_contain_text("29/02/2000")
    expect(page.locator("#history")).to_contain_text("60,25 e 60,5")
    expect(page.locator("#history")).to_contain_text("51,6 e 52")
    expect(page.locator("#history")).to_contain_text("Diário fictício")
    expect(page.locator("#baseline-values dd")).to_have_count(12)
    expect(attachment_button).to_be_visible()
    expect(page.locator("#comparison-values")).to_contain_text("+1,25 cm")
    if not offline:
        old = {"schema": "adipolab.c0.v1", "records": [
            {"date": "2000-02-29", "context": "usual", "sites": {"hip": [64, 60.5]}}
        ]}
        choose("conflito.json", json.dumps(old).encode())
        expect(vault_status).to_contain_text("duas versões")
        expect(page.locator("#history")).to_contain_text("60,25 e 60,5")
        old["records"][0] = {"date": "2000-03-01", "context": "usual", "sites": {"leftThigh": [53, 54]}}
        choose("registro-v1.json", json.dumps(old).encode())
        expect(vault_status).to_contain_text("texto legível")
        expect(page.locator("#history")).to_contain_text("Coxa esquerda · nível sem registro")
        expect(page.locator("#comparison")).to_be_hidden()
        page.locator("#history summary").get_by_text("01/03/2000", exact=True).click()
        page.get_by_role("button", name="Editar sessão de 01/03/2000").click()
        expect(page.locator("#leftThigh-1")).to_have_value("53")
        page.locator("#cancel").click()
        expect(page.locator("#leftThigh-1")).to_be_hidden()
        page.once("dialog", lambda dialog: dialog.accept())
        assert page.evaluate("localStorage.length === 0 && sessionStorage.length === 0")
    page.locator("#lock").click()
    expect(page.locator("#history")).to_be_empty()
    expect(page.locator("#comparison")).to_be_hidden()
    expect(page.locator("#baseline")).to_be_hidden()
    expect(page.locator("#private-attachments")).to_be_hidden()
    expect(page.locator("#attachment-list")).to_be_empty()
    expect(page.locator("#note-food")).to_have_value("")
    expect(password).to_have_value("")
    assert not errors and not remote, (errors, remote)
    context.close()
    print(f"PASS C0 synthetic baseline, notes, attachments, vault migration and round trip: {width}px {scheme} offline={offline}")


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
                    main=page.locator(".cycle-feature").bounding_box()
                    cards=page.locator(".editorial-grid").bounding_box()
                    assert main["x"]+main["width"]<cards["x"],(main,cards)
                else:
                    main=page.locator(".cycle-feature").bounding_box()
                    cards=page.locator(".editorial-grid").bounding_box()
                    assert main["y"]+main["height"]<cards["y"],(main,cards)
                expect(page.locator(".cycle-feature .action")).to_have_attribute("href","#history")
                expect(page.locator(".editorial-card").first).to_have_attribute("href","./c0.html")
                expect(page.locator("#neon-title")).to_contain_text("29 nov 2026")
                expect(page.locator(".snapshot-main strong")).to_have_text("1.409")
                assert page.locator(".cycle-feature .action").bounding_box()["y"]+44 < 590, (width,scheme)
                assert page.locator(".editorial-grid").bounding_box()["y"] < 700,(width,scheme)
                assert page.locator(".editorial-grid").evaluate("(e)=>getComputedStyle(e).gap")==("12px" if width<680 else "24px")
                expect(page.locator(".cycle-feature")).to_have_css("border-radius","26px")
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
                for fg,bg in (("ink","bg"),("ink","paper"),("muted","bg"),("muted","paper"),("brand","paper"),("brand","bg"),("brand","active"),("mint-ink","mint"),("warn","warnbg"),("app-hero-text","app-hero"),("app-hero-muted","app-hero")):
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
                subjects = set()
                for n in range(10):
                    b=page.locator(f'[data-cycle="{n}"]')
                    b.click()
                    expect(b).to_have_attribute("aria-pressed","true")
                    expect(page.locator('[data-cycle][aria-pressed="true"]')).to_have_count(1)
                    expect(page.locator("#record-cycle")).to_have_text(f"C{n}")
                    expect(page.locator("#cycle-number")).to_have_text(f"C{n}")
                    subjects.add(page.locator("#cycle-title").inner_text())
                    assert page.locator("#cycle-criterion").inner_text()
                    assert page.locator("#cycle-source").get_attribute("href").startswith("./evidence.html#")
                    assert b.bounding_box()["height"]>=44
                    link = page.locator("#c0-record-link")
                    if n == 0:
                        expect(link).to_be_visible()
                        expect(link.locator("a")).to_have_attribute("href", "./c0.html")
                    else:
                        expect(link).to_be_hidden()
                assert len(subjects) == 10
                page.locator('.nav a[href="#interpretation"]').click()
                expect(page.locator("#interpretation")).to_be_visible()
                expect(page.locator(".topic-list a")).to_have_count(3)
                page.locator("#interpretation details summary").first.click()
                expect(page.locator("#interpretation details").first).to_have_attribute("open","")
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
                print(f"PASS four screens, Bento geometry, contrast, navigation and privacy: {width}px {scheme}")
        check_c0(browser, base + "/c0.html", 320, "light")
        check_c0(browser, base + "/c0.html", 1440, "dark")
        check_c0(browser, (root / "c0.html").as_uri(), 390, "light", offline=True)
        browser.close()
finally:
    server.shutdown();server.server_close()
