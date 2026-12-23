"""Tests for opening the wheel at the text cursor (openAt). Run: python tests/test_open_at.py"""
import sys
from harness import Page, cfg, check, summary, sync_playwright

near = lambda a, b, d=3: abs(a[0] - b[0]) < d and abs(a[1] - b[1]) < d

def opened(b, sel="#composer", at=(900, 600), **kw):
    """Type into a field, open the wheel with the mouse elsewhere; geometry follows the real wheel."""
    w = Page(b, sync=cfg(openAt="caret", **kw))
    w.focus_end(sel); w.pg.keyboard.type("ok")
    w.open_rl(*at); w.settle(); w.cx, w.cy = w.center()
    return w

with sync_playwright() as p:
    b = p.chromium.launch()

    for sel in ("#composer", "#line", "#rich"):
        w = opened(b, sel); base = w.text(sel)
        check(f"{sel}: opens at the text cursor", w.state()["open"] and near(w.center(), w.caret(sel)), (w.center(), w.caret(sel)))
        w.pg.mouse.move(700, 560, steps=5); w.pg.wait_for_timeout(50)
        check(f"{sel}: no category while the mouse is on its way", w.state()["title"] is None, w.state()["title"])
        w.go(86, 90, steps=8)
        check(f"{sel}: a category opens at its icon", w.state()["title"] == "Gestures & body", w.state()["title"])
        x, y, em = w.state()["cells"][3]
        w.pg.mouse.move(x, y, steps=6); w.pg.mouse.click(x, y); w.pg.wait_for_timeout(80)
        check(f"{sel}: the emoji goes to the text cursor", w.text(sel) == base + em, repr(w.text(sel)))
        w.close()

    # empty rich editors report no caret coordinates; some sites blur the field on pointerdown
    for name, html in (("empty editor", ""), ("empty paragraph", "<p style='margin:0'><br></p>"), ("empty line after br", "abc<br><br>")):
        w = Page(b, sync=cfg(openAt="caret"))
        w.pg.eval_on_selector("#rich", "(e, h) => { e.innerHTML = h; e.style.minHeight = '60px'; }", html)
        w.focus_end("#rich"); w.pg.keyboard.press("Control+End")
        w.open_rl(900, 600); w.settle(); got = w.center()
        w.pg.keyboard.press("Escape"); w.pg.keyboard.type("i"); real = w.pg.evaluate(
            "() => { const r = getSelection().getRangeAt(0).getBoundingClientRect(); return [r.left, (r.top + r.bottom) / 2]; }")
        check(f"{name}: opens at the text cursor", near(got, real, 7), (got, real)); w.close()
    w = Page(b, sync=cfg(openAt="caret")); w.focus_end()
    w.pg.evaluate("() => document.addEventListener('pointerdown', () => document.activeElement.blur())")
    car = w.caret("#composer"); w.open_rl(900, 600); w.settle()
    check("site blurs the field on pointerdown: still the text cursor", near(w.center(), car), w.center()); w.close()

    # the open wheel follows the text cursor
    for sel in ("#composer", "#line", "#rich"):
        w = opened(b, sel); keys = w.pg.keyboard
        for what, act in (("typing", lambda: keys.type("wide text")), ("deleting", lambda: [keys.press("Backspace") for _ in range(6)])):
            act(); w.settle(); w.settle()
            check(f"{sel}: the wheel follows {what}", near(w.center(), w.caret(sel)), (w.center(), w.caret(sel)))
        x0 = w.center()[0]; keys.press("ArrowLeft"); keys.press("ArrowLeft"); w.settle(); w.settle()
        check(f"{sel}: the wheel follows the arrow keys", w.state()["open"] and 5 < x0 - w.center()[0] < 40, (x0, w.center()))
        w.close()

    # default settings, saved before this option existed
    old = cfg(); del old["cfg"]["openAt"]
    w = Page(b, sync=old); w.focus_end(); w.open_rl(900, 600); w.settle()
    check("old settings: the text cursor is the default", near(w.center(), w.caret("#composer")), w.center()); w.close()
    w = Page(b); w.focus_end(); w.open_rl(900, 600); w.settle()
    check("mouse setting: opens under the pointer", near(w.center(), (900, 600)), w.center()); w.close()
    w = Page(b, sync=cfg(openAt="caret")); w.open_rl(900, 600); w.settle()
    check("no text field: opens under the pointer", w.state()["open"] and near(w.center(), (900, 600)), w.center()); w.close()

    # a gesture inside the field itself does not move the text cursor
    for sel in ("#composer", "#rich"):
        w = Page(b, sync=cfg(openAt="caret")); w.focus_end(sel); w.pg.keyboard.type("some words")
        car = w.caret(sel); box = w.pg.locator(sel).bounding_box()
        w.open_rl(box["x"] + 14, box["y"] + 20); w.settle()
        check(f"{sel}: gesture inside the field keeps the text cursor", near(w.center(), car), (w.center(), car)); w.close()

    # unmoved mouse right over an icon: the first click only opens the category
    w = Page(b, sync=cfg(openAt="caret")); w.focus_end(); base = w.text(); car = w.caret("#composer")
    x, y = car[0] + 86, car[1]
    w.open_rl(x, y); w.pg.mouse.click(x, y); w.pg.wait_for_timeout(80)
    check("first click without moving opens the category, inserts nothing", w.text() == base and w.state()["title"] == "Gestures & body", (w.text(), w.state()["title"])); w.close()

    # hold mode: releasing without moving inserts nothing
    w = Page(b, sync=cfg(openAt="caret", mode="hold")); w.focus_end(); base = w.text(); m = w.pg.mouse
    m.move(x, y); m.down(button="right"); m.down(button="left"); m.up(button="left"); m.up(button="right"); w.pg.wait_for_timeout(80)
    check("hold mode: release without moving inserts nothing", w.text() == base and not w.state()["open"], w.text()); w.close()

    # field at the bottom edge: the cut-off wheel slides into view
    w = Page(b, sync=cfg(openAt="caret"))
    w.pg.evaluate("() => { const e = document.querySelector('#line'); e.style.cssText = 'position:fixed;left:400px;bottom:6px;width:400px'; }")
    w.focus_end("#line"); car = w.caret("#line")
    w.open_rl(700, 300); w.settle(); w.cx, w.cy = c = w.center()
    check("bottom edge: the text cursor stays in the transparent center", abs(c[0] - car[0]) < 3 and 0 <= car[1] - c[1] < 32, (c, car))
    w.pg.screenshot(path=sys.argv[1]) if len(sys.argv) > 1 else None
    w.go(20, 180); w.pg.mouse.move(c[0], 795, steps=8); w.settle()
    check("bottom edge: moving to the edge reveals the whole wheel", w.center()[1] <= 800 - 126, w.center())
    w.close()
    b.close()
sys.exit(summary())
