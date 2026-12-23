"""Tests for the settings page (options.html). Run: python tests/test_options.py"""
import json, pathlib, sys
from harness import EXT, stub, check, summary, sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
    pg = ctx.new_page()
    pg.add_init_script(stub({}, {}, "Win32"))
    pg.goto((EXT / "options.html").as_uri()); pg.wait_for_timeout(300)

    check("page is shown once built", pg.eval_on_selector("main", "e => getComputedStyle(e).visibility") == "visible")
    raw = ctx.new_page(); raw.add_init_script(stub({}, {}, "Win32") + "chrome.storage.sync.get = () => new Promise(() => {});")  # settings are still loading
    raw.goto((EXT / "options.html").as_uri())
    check("half-built page stays hidden", raw.eval_on_selector("main", "e => getComputedStyle(e).visibility") == "hidden"); raw.close()
    check("default: click mode, Windows preset", pg.input_value("#mode") == "click" and pg.input_value("#preset") == "rl")
    check("16 sectors rendered", pg.evaluate("document.querySelectorAll('#sectors textarea').length") >= 16)
    check("default: opens at the text cursor", pg.input_value("#openAt") == "caret")
    pg.select_option("#openAt", "mouse")
    pg.select_option("#preset", "custom")
    check("custom shows click fields", pg.is_visible("#customClick") and pg.is_hidden("#customHold"))
    pg.select_option("#second", "middle"); pg.select_option("#first", "left")
    dis = pg.eval_on_selector_all("#second option", "o => o.filter(x => x.disabled).map(x => x.value)")
    check("second button cannot equal the first", dis == ["left"], dis)
    check("warning when the left button goes first", "left button goes first" in pg.inner_text("#warnings"))
    pg.select_option("#mode", "hold")
    check("hold mode shows hold fields", pg.is_visible("#customHold") and pg.is_hidden("#customClick"))

    pg.select_option("#mode", "click"); pg.select_option("#first", "alt"); pg.select_option("#second", "middle"); pg.select_option("#moreOn", "click")
    pg.click("#save"); pg.wait_for_timeout(150)
    saved = pg.evaluate("() => chrome.storage.sync.get('cfg').then(r => r.cfg)")
    check("save stores the trigger", saved["preset"] == "custom" and saved["first"] == "alt" and saved["second"] == "middle" and saved["moreOn"] == "click" and saved["openAt"] == "mouse" and saved["layout"] == 16, saved)

    pg.select_option("#lang", "ru")
    check("language switch translates the page", "Windows" in pg.eval_on_selector_all("#preset option", "o => o[0].textContent") and pg.input_value("#first") == "alt")
    pg.select_option("#lang", "en")

    with pg.expect_download() as dl:
        pg.click("#export")
    data = json.loads(pathlib.Path(dl.value.path()).read_text(encoding="utf-8"))["settings"]
    check("export holds all fields and 16 sectors", all(k in data for k in ("mode", "preset", "first", "second", "hold", "activator", "moreOn", "openAt", "scale", "lang")) and len(data["sectors"]) == 16)
    b.close()
sys.exit(summary())
