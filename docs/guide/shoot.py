"""Re-take every screenshot the guide uses, from the running app.

    1. rm -f data/ledger.db data/api_audit.db
    2. KISANCERT_RATE_PER_MINUTE=100000 KISANCERT_RATE_BURST=100000 \
           python3 -m uvicorn src.api.main:app --port 8077 &
    3. python3 docs/guide/shoot.py            (needs Playwright + Chromium)
    4. stop the server, then rm -f data/ledger.db data/api_audit.db

The rate limit is raised only so the script is not throttled. The ledger must be
empty at the start: the farmer-page shots look certificates up by number.
Devanagari, Kannada and Tamil need the Noto fonts (fonts-noto-core).
"""
import asyncio
import os
import sys

from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "img")
BASE = os.environ.get("KISANCERT_URL", "http://127.0.0.1:8077")
CHROMIUM = os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium")


async def el(pg, sel, name):
    e = await pg.query_selector(sel)
    assert e, f"{name}: no element for {sel}"
    await e.scroll_into_view_if_needed()
    await pg.mouse.move(1, 1)          # keep the pointer off the buttons: no hover state in the shot
    await e.screenshot(path=f"{OUT}/{name}.png")


async def run(pg):
    await pg.click("#runBtn")
    await pg.wait_for_selector("#result .verdict")
    await pg.wait_for_timeout(350)


async def audit(pg, preset, **over):
    await pg.click(f'[data-preset="{preset}"]')
    for k, v in over.items():
        if k == "deny_reason_code":
            await pg.fill(f"#{k}", v)
        else:
            await pg.select_option(f"#{k}", v)
    await run(pg)


async def cert_no(pg):
    txt = await pg.inner_text("#result .cert h3, #result .cert .head, #result .cert")
    import re
    m = re.search(r"certificate\s*#\s*(\d+)", txt, re.I)
    assert m, txt[:200]
    return int(m.group(1))


async def main():
    os.makedirs(OUT, exist_ok=True)
    errs, seqs = [], {}
    async with async_playwright() as p:
        # A date input draws itself from the browser's UI language, not the page's
        # locale: without these two settings it shows 09/01/2026 for 1 September.
        b = await p.chromium.launch(executable_path=CHROMIUM, args=["--lang=en-GB"],
                                    env={**os.environ, "LANGUAGE": "en_GB:en"})
        ctx = await b.new_context(viewport={"width": 1280, "height": 900},
                                  device_scale_factor=1.5, color_scheme="light",
                                  locale="en-GB")
        pg = await ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept("2026-09-01")))
        await pg.goto(BASE)
        await pg.wait_for_selector("#runBtn")

        await el(pg, "header", "c_header")
        await pg.evaluate("document.querySelector('header').style.position='static'")
        await pg.click('[data-preset="tenant"]')
        await el(pg, "#p-audit .cols > .card:nth-of-type(1)", "c_form_tenant")

        # the flagship case, in pieces
        await run(pg)
        seqs["tenant"] = await cert_no(pg)
        await pg.click("details.derivation summary")
        await pg.wait_for_timeout(200)
        await el(pg, "#result .verdict", "c_verdict_blocked")
        await el(pg, "#result .provision", "c_provision")
        await el(pg, "#result dl.facts", "c_facts")
        await el(pg, "#result .breaches", "c_breaches")
        await el(pg, "#result details.derivation", "c_derivation")
        await el(pg, "#result .cert", "c_cert")

        # Verify and Tamper on that same certificate. Before the canonical-form fix
        # Verify called this one Altered; it must now say Valid.
        await pg.click("#vBtn")
        await pg.wait_for_selector("#vres.show")
        await pg.wait_for_timeout(200)
        await el(pg, "#result .cert .foot", "c_verify_ok")
        await pg.click("#tBtn")
        await pg.wait_for_timeout(500)
        await el(pg, "#result .cert .foot", "c_verify_tampered")

        # a State-advisory case
        await audit(pg, "entitled")

        # a lawful refusal that stands
        await audit(pg, "prudential")
        await el(pg, "#result .provision", "c_provision_lender")

        # approval under the older law
        await audit(pg, "oldlaw")

        # the recorded ground contradicted by the file
        await audit(pg, "prudential", prior_default="0")
        await el(pg, "#result .flag", "c_flag_unsupported")

        # free text, read by the classifier
        await audit(pg, "freetext")
        seqs["freetext"] = await cert_no(pg)
        await el(pg, "#result dl.facts", "c_facts_freetext")
        flags = await pg.query_selector_all("#result .flag")
        assert flags, "no flag on the free-text result"
        await flags[0].screenshot(path=f"{OUT}/c_flag_freetext.png")

        # free text that the classifier declines to act on
        await audit(pg, "freetext", deny_reason_code="patta not available")
        await el(pg, "#result dl.facts", "c_facts_patta")

        # no reason at all: the fallback
        await audit(pg, "entitled", deny_reason_code="")
        await el(pg, "#result .flag", "c_flag_nocode")

        # identical facts, two dates
        await pg.click('[data-preset="beforekcc"]')
        await pg.click("#compareBtn")
        await pg.wait_for_selector("#result table", timeout=20000)
        await pg.wait_for_timeout(350)
        await el(pg, "#result .card", "c_compare")
        await el(pg, ".presets", "c_presets")

        # evidence
        await pg.click('[data-panel="p-evidence"]')
        await pg.wait_for_selector("#gradientChart .track")
        await pg.wait_for_timeout(400)
        await el(pg, "#p-evidence .card:nth-of-type(1)", "c_evidence_gradient")
        await el(pg, "#p-evidence .card:nth-of-type(2)", "c_evidence_calib")

        # registry, now and in 2018
        await pg.click('[data-panel="p-registry"]')
        await pg.wait_for_selector("#instrTable tr")
        await pg.wait_for_timeout(500)
        await el(pg, "#p-registry .card:nth-of-type(1)", "c_registry_now")
        await el(pg, "#p-registry .card:nth-of-type(2)", "c_keys")
        await pg.click('[data-regdate="2018-01-01"]')
        await pg.wait_for_timeout(800)
        await el(pg, "#p-registry .card:nth-of-type(1)", "c_registry_2018")

        # ledger
        await pg.click('[data-panel="p-ledger"]')
        await pg.click("#chainBtn")
        await pg.wait_for_selector("#chainOut .verdict")
        await pg.wait_for_timeout(300)
        await pg.click("#logBtn")
        await pg.wait_for_timeout(800)
        await el(pg, "#p-ledger .card:nth-of-type(1)", "c_ledger_chain")
        await el(pg, "#p-ledger .card:nth-of-type(2)", "c_ledger_log")

        # dark theme
        await pg.click('[data-panel="p-audit"]')
        await pg.click('[data-preset="tenant"]')
        await run(pg)
        await pg.click("#themeBtn")
        await pg.wait_for_timeout(400)
        await pg.evaluate("window.scrollTo(0,0)")
        await pg.screenshot(path=f"{OUT}/c_dark.png",
                            clip={"x": 0, "y": 0, "width": 1280, "height": 560})
        await ctx.close()

        # the farmer's page, at phone width
        ctx2 = await b.new_context(viewport={"width": 420, "height": 900},
                                   device_scale_factor=1.5, locale="en-GB")
        fp = await ctx2.new_page()
        fp.on("pageerror", lambda e: errs.append(str(e)))
        for seq, lang, name in ((seqs["tenant"], "en", "f_en_recorded"),
                                (seqs["freetext"], "en", "f_en_classified"),
                                (seqs["tenant"], "ta", "f_ta"),
                                (seqs["tenant"], "hi", "f_hi")):
            await fp.goto(f"{BASE}/certificate/{seq}?lang={lang}")
            await fp.wait_for_selector(".quote")
            await fp.wait_for_timeout(700)
            await fp.screenshot(path=f"{OUT}/{name}.png", full_page=True)
        await b.close()
    print("certificate numbers:", seqs)
    print("page errors:", errs or "none")
    return 1 if errs else 0


sys.exit(asyncio.run(main()))
